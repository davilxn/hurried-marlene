"""BRPW-MARLENE (Du et al., ICDM 2025) e as variantes com seleção de pares (top-k φ, aleatório, placebo).

Reimplementado a partir de learners/BRPWMarlene.java e learners/DLearner.java
(ver reports/implementacao.md, seções 6 e 7).

Otimização importante: um classificador PW recebe x concatenado a um rótulo
binário. Logo, por exemplo, só existem duas entradas possíveis (rótulo = 0 ou
1). Calculamos os dois votos uma vez e os reaproveitamos em todas as
dependências-alvo, em vez de chamar o modelo |L| vezes como no Java.
Pares inativos (congelados) não treinam, não detectam drift e não votam.
"""

from __future__ import annotations

import numpy as np

from .br_marlene import BRMarlene
from .perf import PerfTable
from .selection import PairSelector
from .sublearner import LearnerConfig, SubLearner

DEP_KEY = "__dep_label__"


class BRPWMarlene:
    def __init__(
        self,
        n_labels: int,
        cfg: LearnerConfig | None = None,
        selector: PairSelector | None = None,
        target_stream: int = 0,
        faithful_pw_bug: bool = False,
        placebo: bool = False,
    ):
        self.L = n_labels
        self.cfg = cfg or LearnerConfig()
        self.rng = np.random.default_rng(self.cfg.seed + 1)
        self.target = target_stream
        self.faithful_pw_bug = faithful_pw_bug
        self.br = BRMarlene(n_labels, self.cfg, target_stream)
        self.selector = selector or PairSelector(n_labels, mode="all", seed=self.cfg.seed)
        self.dlearners: list[SubLearner] = []
        self.dlists: dict[int, dict[int, list[int]]] = {}  # stream -> par p=i*L+j -> índices
        self.dperf = PerfTable(n_labels * n_labels, capacity=max(64, 2 * n_labels * n_labels))
        self.t = 0
        self.n_dep_drifts = 0
        self._xaug_t = -1
        self._xaug = None
        # placebo: a entrada extra do PW vira ruído Bernoulli com a
        # taxa de positivos (com esquecimento) de y_i, no treino e na predição
        self.placebo = placebo
        self._pl_rng = np.random.default_rng(self.cfg.seed + 104729)
        self._pl_n = 0.0
        self._pl_pos = np.zeros(n_labels)

    def _placebo_noise(self) -> np.ndarray:
        rate = self._pl_pos / self._pl_n if self._pl_n > 0 else np.full(self.L, 0.5)
        return (self._pl_rng.random(self.L) < rate).astype(int)

    def _placebo_update(self, y) -> None:
        self._pl_n = 0.995 * self._pl_n + 1.0
        self._pl_pos = 0.995 * self._pl_pos + np.asarray(y, dtype=float)

    # --- utilidades -------------------------------------------------------

    def _aug(self, x: dict):
        if self._xaug_t != self.t:
            self._xaug = ({**x, DEP_KEY: 0}, {**x, DEP_KEY: 1})
            self._xaug_t = self.t
        return self._xaug

    def _new_dlearner(self, learner: SubLearner | None = None) -> int:
        learner = learner or SubLearner(self.cfg, self.rng)
        self.dlearners.append(learner)
        self.dperf.add_row()
        return len(self.dlearners) - 1

    def _active_pairs(self) -> np.ndarray:
        """Índices p dos pares ativos (i -> j)."""
        ii, jj = np.nonzero(self.selector.active)
        return ii * self.L + jj

    def _active_rows(self, active_pairs) -> np.ndarray:
        rows = []
        for plist in self.dlists.values():
            for p in active_pairs:
                rows.extend(plist.get(int(p), ()))
        return np.array(sorted(rows), dtype=int)

    def _dep_votes(self, x: dict, rows) -> np.ndarray:
        """Votos brutos dos PW em x+[0] e x+[1]; forma (R, 2 valores, 2 classes)."""
        x0, x1 = self._aug(x)
        out = np.zeros((len(rows), 2, 2))
        for r, idx in enumerate(rows):
            d = self.dlearners[idx]
            out[r, 0] = d.vote(x0, key=("pw", self.t, 0))
            out[r, 1] = d.vote(x1, key=("pw", self.t, 1))
        return out

    def _pair_votes(self, x: dict, rows, inp, ti) -> np.ndarray:
        """Voto bruto de cada PW (linha) em cada dependência-alvo (coluna); forma (R, C, 2).

        A entrada extra da dependência (ti, tj) é inp[ti]. No modo normal, os dois votos
        possíveis (entrada 0 ou 1) são calculados uma vez por PW (D5). No modo tradicional,
        cada PW é consultado uma vez por rótulo de origem ti, como no laço `for ti` do
        BRPWMarlene.java; os votos são os mesmos, só o número de chamadas muda.
        """
        if not self.cfg.literal:
            VD = self._dep_votes(x, rows)
            return VD[:, inp[ti], :]
        x_aug = self._aug(x)
        srcs, pos = np.unique(ti, return_inverse=True)
        out = np.zeros((len(rows), len(srcs), 2))
        for r, idx in enumerate(rows):
            d = self.dlearners[idx]
            for k, src in enumerate(srcs):
                out[r, k] = d.vote(x_aug[int(inp[src])])
        return out[:, pos, :]

    def n_active_dlearners(self) -> int:
        return len(self._active_rows(self._active_pairs()))

    def n_learners(self) -> int:
        return self.br.n_learners() + len(self.dlearners)

    # --- predição ---------------------------------------------------------

    def predict_proba(self, x: dict) -> np.ndarray:
        V = self.br.predict_proba(x)  # (L, 2), normalizado
        yhat = (V[:, 1] > V[:, 0]).astype(int)
        pairs = self._active_pairs()
        rows = self._active_rows(pairs)
        if len(pairs) == 0 or len(rows) == 0:
            return V
        ti, tj = pairs // self.L, pairs % self.L
        inp = self._placebo_noise() if self.placebo else yhat
        v = self._pair_votes(x, rows, inp, ti)  # (R, C, 2)
        neg, pos = self.dperf.weighted_vote(v[:, :, 0], v[:, :, 1], rows=rows, cols=pairs)
        s = neg + pos
        neg = np.divide(neg, s, out=np.zeros_like(neg), where=s > 0)
        pos = np.divide(pos, s, out=np.zeros_like(pos), where=s > 0)
        conf = V.max(axis=1)  # P(y_i) da predição BR
        F = V.copy()
        np.add.at(F[:, 0], tj, conf[ti] * neg)
        np.add.at(F[:, 1], tj, conf[ti] * pos)
        return F

    def predict(self, x: dict) -> np.ndarray:
        F = self.predict_proba(x)
        return (F[:, 1] > F[:, 0]).astype(int)

    # --- treino -----------------------------------------------------------

    def learn(self, x: dict, y, stream: int = 0) -> None:
        y = np.asarray(y, dtype=int)
        is_target = stream == self.target
        self.br.learn(x, y, stream)
        if is_target:
            self.selector.observe(y)

        plist = self.dlists.setdefault(stream, {})
        pairs = self._active_pairs()
        x_aug = self._aug(x)
        inp = self._placebo_noise() if self.placebo else y  # entrada do PW no treino
        for p in pairs:
            p = int(p)
            i, j = divmod(p, self.L)
            if p not in plist:
                plist[p] = [self._new_dlearner()]
            lst = plist[p]
            xi = x_aug[inp[i]]
            new = self.dlearners[lst[-1]].detect_drift(xi, int(y[j]), key=("pw", self.t, int(inp[i])))
            if new is not None:
                if is_target:
                    self.dperf.reset_column(p)
                lst.append(self._new_dlearner(new))
                self.n_dep_drifts += 1
            self.dlearners[lst[-1]].learn(xi, int(y[j]))

        if is_target and len(pairs) > 0:
            rows = self._active_rows(pairs)
            ti, tj = pairs // self.L, pairs % self.L
            v = self._pair_votes(x, rows, inp, ti)  # após o treino
            self.dperf.update(v[:, :, 0], v[:, :, 1], y[tj], rows=rows, cols=pairs,
                              faithful_pw_bug=self.faithful_pw_bug)

        if is_target and self.placebo:
            self._placebo_update(y)
        self.t += 1
        if is_target:
            self.selector.step(self.t, self.br.last_drift_labels)
