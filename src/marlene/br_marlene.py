"""BR-MARLENE (Du et al., ICDM 2025), reimplementado a partir de learners/BRMarlene.java.

Uso prequential:
    pred = model.predict_proba(x)   # (L, 2)
    model.learn(x, y)               # y: vetor binário (L,)
"""

from __future__ import annotations

import numpy as np

from .perf import PerfTable
from .sublearner import LearnerConfig, SubLearner


class BRMarlene:
    def __init__(self, n_labels: int, cfg: LearnerConfig | None = None, target_stream: int = 0):
        self.L = n_labels
        self.cfg = cfg or LearnerConfig()
        self.rng = np.random.default_rng(self.cfg.seed)
        self.target = target_stream
        self.learners: list[SubLearner] = []  # todos, em ordem de criação (linha da PerfTable)
        self.lists: dict[int, list[list[int]]] = {}  # stream -> rótulo -> índices em learners
        self.perf = PerfTable(n_labels)
        self.t = 0  # passo atual (chave do cache de votos)
        self.n_drifts = 0
        self.last_drift_labels: list[int] = []  # rótulos-alvo com drift no último learn()

    # --- utilidades -------------------------------------------------------

    def _new_learner(self, learner: SubLearner | None = None) -> int:
        learner = learner or SubLearner(self.cfg, self.rng)
        self.learners.append(learner)
        self.perf.add_row()
        return len(self.learners) - 1

    def _votes(self, x: dict) -> np.ndarray:
        """Votos brutos de todos os sub-classificadores, forma (H, 2)."""
        if not self.learners:
            return np.zeros((0, 2))
        return np.stack([lc.vote(x, key=("br", self.t)) for lc in self.learners])

    # --- predição ---------------------------------------------------------

    def predict_proba(self, x: dict) -> np.ndarray:
        """Votos normalizados por rótulo, forma (L, 2)."""
        if not self.learners:
            return np.zeros((self.L, 2))
        V = self._votes(x)
        neg, pos = self.perf.weighted_vote(V[:, 0:1], V[:, 1:2])
        out = np.stack([neg, pos], axis=1)
        s = out.sum(axis=1, keepdims=True)
        return np.divide(out, s, out=np.zeros_like(out), where=s > 0)

    def predict(self, x: dict) -> np.ndarray:
        P = self.predict_proba(x)
        return (P[:, 1] > P[:, 0]).astype(int)

    # --- treino -----------------------------------------------------------

    def learn(self, x: dict, y, stream: int = 0) -> None:
        y = np.asarray(y, dtype=int)
        is_target = stream == self.target
        if stream not in self.lists:
            self.lists[stream] = [[self._new_learner()] for _ in range(len(y))]
        lists = self.lists[stream]
        key = ("br", self.t)
        self.last_drift_labels = []

        for i in range(len(y)):
            latest = self.learners[lists[i][-1]]
            new = latest.detect_drift(x, int(y[i]), key=key)
            if new is not None:
                if is_target:
                    self.perf.reset_column(i)
                    self.last_drift_labels.append(i)
                lists[i].append(self._new_learner(new))
                self.n_drifts += 1
            self.learners[lists[i][-1]].learn(x, int(y[i]))

        if is_target:
            # votos após o treino (só os sub-classificadores treinados mudaram; o cache cuida do resto)
            V = self._votes(x)
            self.perf.update(V[:, 0:1], V[:, 1:2], y)
        self.t += 1

    # --- diagnóstico ------------------------------------------------------

    def n_learners(self) -> int:
        return len(self.learners)
