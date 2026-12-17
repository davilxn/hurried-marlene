"""Sub-classificador binário do MARLENE (BLearner/DLearner do Java).

Envolve uma Hoeffding Tree do River, com reamostragem Poisson para
desbalanceamento e um detector de drift (DDM-OCI por padrão).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np
from river import tree

from .ddm_oci import DDMOCI, DRIFT, WARNING
from .java_random import java_poisson_fresh


@dataclass
class LearnerConfig:
    poisson_mode: str = "java"  # "java" (reproduz o Java oficial) ou "random"
    seed: int = 1
    make_model: Callable = field(default=lambda: tree.HoeffdingTreeClassifier())
    make_detector: Callable = field(default=lambda: DDMOCI())
    # modo tradicional: sem cache de votos e, no BRPW, uma chamada da árvore por rótulo
    # de origem, como no Java (reports/implementacao.md, D4 e D5). Não muda as predições.
    literal: bool = False


class SubLearner:
    _counter = 0
    model_calls = 0  # chamadas à árvore (predict_proba_one) no processo; ver experiments/run.py

    def __init__(self, cfg: LearnerConfig, rng: np.random.Generator):
        self.cfg = cfg
        self.rng = rng
        self.model = cfg.make_model()
        self.detector = cfg.make_detector()
        self.n_pos = 0
        self.n_neg = 0
        self.reserve: SubLearner | None = None
        self.version = 0  # incrementa a cada treino (invalida o cache de votos)
        self._cache: dict = {}
        SubLearner._counter += 1
        self.uid = SubLearner._counter

    # --- predição ---------------------------------------------------------

    def vote(self, x: dict, key=None) -> np.ndarray:
        """Voto bruto normalizado [p0, p1] (BLearner.getVotesForInstance).

        `key` identifica a entrada dentro do passo atual; com a mesma key e
        sem treino no meio, o voto é reaproveitado do cache.
        """
        if self.cfg.literal:
            key = None
        if key is not None:
            hit = self._cache.get(key)
            if hit is not None and hit[0] == self.version:
                return hit[1]
        proba = self.model.predict_proba_one(x)
        SubLearner.model_calls += 1
        v = np.array([proba.get(0, 0.0), proba.get(1, 0.0)], dtype=float)
        s = v.sum()
        v = v / s if s > 0 else np.zeros(2)
        if key is not None:
            if len(self._cache) > 4:
                self._cache.clear()
            self._cache[key] = (self.version, v)
        return v

    # --- treino -----------------------------------------------------------

    def _poisson_k(self, lam: float) -> int:
        if self.cfg.poisson_mode == "java":
            return java_poisson_fresh(lam, self.cfg.seed)
        return int(self.rng.poisson(lam))

    def learn(self, x: dict, y: int) -> None:
        if y == 0:
            self.n_neg += 1
        else:
            self.n_pos += 1
        m = max(self.n_neg, self.n_pos)
        lam = m / self.n_neg if y == 0 else m / self.n_pos
        k = self._poisson_k(lam)
        if k > 0:
            self.model.learn_one(x, y, w=float(k))
            self.version += 1

    def detect_drift(self, x: dict, y: int, key=None) -> "SubLearner | None":
        """Alimenta o detector com o acerto atual. Retorna o novo sub-classificador em caso de drift."""
        v = self.vote(x, key)
        pred = 1 if v[1] > v[0] else 0
        level = self.detector.update(pred == y, y)
        if level == WARNING:
            if self.reserve is None:
                self.reserve = SubLearner(self.cfg, self.rng)
            self.reserve.learn(x, y)
        elif level == DRIFT:
            new = self.reserve if self.reserve is not None else SubLearner(self.cfg, self.rng)
            self.reserve = None
            return new
        else:
            self.reserve = None
        return None
