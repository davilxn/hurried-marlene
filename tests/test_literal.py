"""Modo tradicional (--literal): mesmas predições do modo normal, com o número de chamadas do Java.

O modo normal reaproveita votos (cache, D4) e calcula só os dois votos possíveis de
cada classificador de par (D5). O modo tradicional chama a árvore sempre que o
BRPWMarlene.java chamaria. Como consultar a árvore não altera a árvore, as
predições têm de ser idênticas, bit a bit.
"""

import numpy as np
import pytest

from evaluation.prequential import run_prequential
from marlene.br_marlene import BRMarlene
from marlene.brpw_marlene import BRPWMarlene
from marlene.selection import PairSelector
from marlene.sublearner import LearnerConfig, SubLearner
from streams.synthetic import make_dependency_stream


def _run(method, literal, poisson, placebo=False, k=2):
    X, Y, _ = make_dependency_stream(n=500, n_features=5, n_base=3, n_dep=2, drift_at=250, seed=5)
    L = Y.shape[1]
    cfg = LearnerConfig(poisson_mode=poisson, seed=7, literal=literal)
    if method == "br":
        model = BRMarlene(L, cfg)
    else:
        sel = PairSelector(L, mode=method, k=k, reselect_every=50, seed=7)
        model = BRPWMarlene(L, cfg, selector=sel, placebo=placebo)
    SubLearner.model_calls = 0
    res = run_prequential(model, X, Y, window=50)
    return res["preds"], SubLearner.model_calls, model


@pytest.mark.parametrize("method,placebo", [("br", False), ("all", False), ("topk", False),
                                            ("random", False), ("random", True)])
@pytest.mark.parametrize("poisson", ["random", "java"])
def test_literal_gives_identical_predictions(method, placebo, poisson):
    p_fast, calls_fast, m_fast = _run(method, False, poisson, placebo)
    p_lit, calls_lit, m_lit = _run(method, True, poisson, placebo)
    assert np.array_equal(p_fast, p_lit)
    assert m_fast.n_learners() == m_lit.n_learners()
    assert calls_lit > calls_fast


def test_literal_pair_calls_per_source_label():
    """No BRPW completo, cada PW é consultado uma vez por rótulo de origem (L vezes), como no Java."""
    X, Y, _ = make_dependency_stream(n=1, n_features=5, n_base=3, n_dep=2, drift_at=None, seed=5)
    L = Y.shape[1]
    cfg = LearnerConfig(poisson_mode="random", seed=7, literal=True)
    m = BRPWMarlene(L, cfg)
    x = dict(enumerate(X[0]))
    m.learn(x, Y[0])  # cria 1 BR por rótulo e 1 PW por par
    n_br, n_pw = L, L * (L - 1)
    SubLearner.model_calls = 0
    m.predict(x)
    assert SubLearner.model_calls == n_br + n_pw * L
