"""Seleção de pares do BRPW-MARLENE.

active[i, j] = True significa que o par i -> j está ativo: existe um
classificador PW que recebe x e a informação do rótulo i para prever y_j, e a
dependência-alvo (i, j) entra na ponderação e na predição do rótulo j.

Modos:
* "all":    todos os pares (BRPW-MARLENE completo);
* "topk":   para cada rótulo alvo j, os k rótulos i de maior |phi(y_i, y_j)|, com phi
            estimado online com esquecimento; a seleção é refeita a cada
            `reselect_every` exemplos e quando o BR detecta drift;
* "random": para cada rótulo alvo j, k rótulos i sorteados uma única vez (controle).

`reselect`: por padrão, o top-k resseleciona e o aleatório não. Os controles adicionais
invertem isso:
* top-k estático (`reselect=False`): seleção por phi só em t = `reselect_every`;
* aleatório ressorteado (`reselect=True`): novo sorteio sempre que o top-k resselecionaria.

A primeira seleção acontece em t = `reselect_every`. Pares que saem ficam
congelados: não treinam, não detectam drift e não votam, e voltam com o que
aprenderam se forem escolhidos de novo. Ver reports/implementacao.md, seção 7 e D6.
"""

from __future__ import annotations

import numpy as np

MODES = ("all", "topk", "random")


class PhiTracker:
    """Coeficiente phi entre pares de rótulos binários, com esquecimento exponencial."""

    def __init__(self, n_labels: int, decay: float = 0.995):
        self.decay = decay
        self.n = 0.0
        self.n1 = np.zeros(n_labels)
        self.n11 = np.zeros((n_labels, n_labels))

    def update(self, y) -> None:
        y = np.asarray(y, dtype=float)
        d = self.decay
        self.n = d * self.n + 1.0
        self.n1 = d * self.n1 + y
        self.n11 = d * self.n11 + np.outer(y, y)

    def phi(self) -> np.ndarray:
        n, a = self.n, self.n1
        num = n * self.n11 - np.outer(a, a)
        var = a * (n - a)
        den = np.sqrt(np.clip(np.outer(var, var), 0.0, None))
        out = np.zeros_like(num)
        np.divide(num, den, out=out, where=den > 1e-12)
        np.fill_diagonal(out, 0.0)
        return np.clip(out, -1.0, 1.0)


class PairSelector:
    def __init__(self, n_labels: int, mode: str = "all", k: int = 3, phi_decay: float = 0.995,
                 reselect_every: int = 100, reselect_on_drift: bool = True, seed: int = 1,
                 reselect: bool | None = None):
        assert mode in MODES, mode
        L = n_labels
        self.L = L
        self.mode = mode
        self.k = min(k, L - 1)
        self.reselect_every = reselect_every
        self.reselect_on_drift = reselect_on_drift
        # None = padrão de cada modo: top-k resseleciona, aleatório sorteia uma vez
        self.reselect = (mode == "topk") if reselect is None else bool(reselect)
        self.rng = np.random.default_rng(seed + 7919)
        # desempate fixo e minúsculo, para que empates não dependam da ordem dos rótulos
        self._jitter = self.rng.uniform(0, 1e-9, size=(L, L))
        self.tracker = PhiTracker(L, phi_decay)
        self.active = np.zeros((L, L), dtype=bool)
        if mode == "all":
            self.active[:] = True
            np.fill_diagonal(self.active, False)
        self.history: list[tuple[int, np.ndarray]] = []
        self.n_reselections = 0
        self._selected_once = False

    def observe(self, y) -> None:
        if self.mode == "topk":
            self.tracker.update(y)

    def _select(self) -> np.ndarray:
        L, k = self.L, self.k
        new = np.zeros((L, L), dtype=bool)
        if self.mode == "topk":
            score = np.abs(self.tracker.phi()) + self._jitter
            for j in range(L):
                order = [i for i in np.argsort(-score[:, j]) if i != j]
                new[order[:k], j] = True
        else:  # random
            for j in range(L):
                cand = np.array([i for i in range(L) if i != j])
                new[self.rng.permutation(cand)[:k], j] = True
        return new

    def step(self, t: int, drift_labels) -> bool:
        """Chamado após cada exemplo (t = nº de exemplos vistos). Retorna True se reselecionou."""
        if self.mode == "all":
            return False
        if not self._selected_once:
            due = t >= self.reselect_every
        elif not self.reselect:
            due = False
        else:
            due = t % self.reselect_every == 0 or (self.reselect_on_drift and len(drift_labels) > 0)
        if not due:
            return False
        self.active = self._select()
        self._selected_once = True
        self.n_reselections += 1
        self.history.append((t, self.active.copy()))
        return True
