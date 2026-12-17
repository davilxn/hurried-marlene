"""Stream sintético multi-rótulo com dependências conhecidas entre pares de rótulos.

Estrutura:
* `n_base` rótulos "base": y_b = 1[w_b . x + ruído > limiar], com cerca de
  `base_rate` de positivos.
* `n_dep` rótulos "dependentes": cada um tem um rótulo-pai base;
  y_j = y_pai com probabilidade `fidelity`, senão Bernoulli(base_rate).
* Drift abrupto na estrutura de dependências em `drift_at`: os pais dos
  rótulos dependentes são permutados (os rótulos base não mudam).

Rótulos base sem filho (quando n_dep < n_base) não têm dependência verdadeira.
A matriz de dependências verdadeiras (simétrica) de cada fase é retornada para
medir a precisão e a revocação da seleção de pares.
"""

from __future__ import annotations

import numpy as np
from scipy.stats import norm


def make_dependency_stream(
    n: int = 10000,
    n_features: int = 10,
    n_base: int = 4,
    n_dep: int = 4,
    fidelity: float = 0.9,
    base_rate: float = 0.3,
    noise: float = 0.5,
    drift_at: int | None = 5000,
    seed: int = 1,
):
    rng = np.random.default_rng(seed)
    L = n_base + n_dep
    X = rng.normal(size=(n, n_features))
    W = rng.normal(size=(n_base, n_features))
    sd = np.sqrt((W ** 2).sum(1) + noise ** 2)
    thr = norm.ppf(1 - base_rate) * sd
    Yb = (X @ W.T + noise * rng.normal(size=(n, n_base)) > thr).astype(int)

    parents1 = np.arange(n_dep) % n_base
    if drift_at is not None:
        # permutação cíclica dos pais: todos os pares verdadeiros mudam
        parents2 = (parents1 + max(1, n_base // 2)) % n_base
    else:
        parents2 = parents1

    Y = np.zeros((n, L), dtype=int)
    Y[:, :n_base] = Yb
    phase2 = np.zeros(n, dtype=bool)
    if drift_at is not None:
        phase2[drift_at:] = True
    for d in range(n_dep):
        par = np.where(phase2, parents2[d], parents1[d])
        copy = rng.random(n) < fidelity
        indep = (rng.random(n) < base_rate).astype(int)
        Y[:, n_base + d] = np.where(copy, Yb[np.arange(n), par], indep)

    def dep_matrix(parents):
        D = np.zeros((L, L), dtype=bool)
        for d, p in enumerate(parents):
            D[p, n_base + d] = D[n_base + d, p] = True
        return D

    info = {
        "true_deps": [dep_matrix(parents1), dep_matrix(parents2)],
        "drift_at": drift_at,
        "parents": [parents1.tolist(), parents2.tolist()],
        "n_base": n_base,
        "n_dep": n_dep,
    }
    return X, Y, info
