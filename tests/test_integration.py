"""Testes de integração rápidos dos modelos completos."""

import numpy as np

from evaluation.prequential import run_prequential
from marlene.br_marlene import BRMarlene
from marlene.brpw_marlene import BRPWMarlene
from marlene.selection import PairSelector
from marlene.sublearner import LearnerConfig
from streams.synthetic import make_dependency_stream


def _stream(n=600):
    return make_dependency_stream(n=n, n_features=5, n_base=2, n_dep=2, drift_at=None, seed=3)


def test_br_runs_and_beats_trivial():
    X, Y, _ = _stream()
    res = run_prequential(BRMarlene(Y.shape[1], LearnerConfig(poisson_mode="random")), X, Y, window=60)
    assert res["preds"].shape == Y.shape
    assert res["metrics"]["macro_gmean"] > 0.3  # prever sempre a classe 0 daria 0


def test_brpw_full_has_all_pairs():
    X, Y, _ = _stream(200)
    L = Y.shape[1]
    m = BRPWMarlene(L, LearnerConfig(poisson_mode="random"))
    run_prequential(m, X, Y, window=20)
    assert m.n_active_dlearners() >= L * (L - 1)


def test_topk_selects_true_pairs():
    X, Y, info = _stream(800)
    L = Y.shape[1]
    sel = PairSelector(L, mode="topk", k=1, reselect_every=100, seed=1)
    m = BRPWMarlene(L, LearnerConfig(poisson_mode="random"), selector=sel)
    run_prequential(m, X, Y, window=80)
    assert sel.n_reselections > 0
    assert np.array_equal(sel.active, info["true_deps"][0])
    # top-k com k=1 usa no máximo L pares
    assert sel.active.sum() == L


def test_random_selection_is_fixed():
    L = 5
    sel = PairSelector(L, mode="random", k=2, reselect_every=10, seed=4)
    for t in range(1, 60):
        sel.step(t, [0] if t % 7 == 0 else [])
    assert sel.n_reselections == 1
    assert (sel.active.sum(axis=0) == 2).all()
    assert not sel.active.diagonal().any()
