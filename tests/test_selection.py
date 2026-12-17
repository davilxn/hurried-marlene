"""Seleção de pares: phi com esquecimento, top-k, aleatório, calendário e placebo."""

import math

import numpy as np
import pytest

from marlene.brpw_marlene import BRPWMarlene
from marlene.selection import PairSelector, PhiTracker
from marlene.sublearner import LearnerConfig


def test_phi_hand_case():
    # a = (1,1,0,0), b = (1,0,0,0): phi = (4·1 − 2·1) / sqrt(2·2·1·3) = 2 / sqrt(12)
    tr = PhiTracker(2, decay=1.0)
    for v in [(1, 1), (1, 0), (0, 0), (0, 0)]:
        tr.update(v)
    assert tr.phi()[0, 1] == pytest.approx(2 / math.sqrt(12))


def test_phi_forgetting_weights_recent_examples():
    # decaimento 0,5: o último exemplo pesa 1, o anterior 0,5, ...
    tr = PhiTracker(2, decay=0.5)
    tr.update((1, 0))
    tr.update((1, 1))
    assert tr.n == pytest.approx(1.5)
    np.testing.assert_allclose(tr.n1, [1.5, 1.0])
    assert tr.n11[0, 1] == pytest.approx(1.0)


def _feed(sel, L, n=1200, seed=0, drift_every=350):
    rng = np.random.default_rng(seed)
    base = rng.random((n, 3)) < 0.3
    for t in range(n):
        y = np.zeros(L, dtype=int)
        y[:3] = base[t]
        y[3:] = np.where(rng.random(L - 3) < 0.8, y[np.arange(L - 3) % 3], rng.random(L - 3) < 0.3)
        sel.observe(y)
        drift = [t % L] if (t > 0 and t % drift_every == 0) else []
        sel.step(t + 1, drift)
    return sel


@pytest.mark.parametrize("mode", ["topk", "random"])
def test_k_pairs_per_target_and_no_self_pairs(mode):
    L = 8
    s = _feed(PairSelector(L, mode=mode, k=3, seed=2), L, n=500)
    for _, act in s.history:
        assert np.all(act.sum(axis=0) == 3)
        assert not np.any(np.diag(act))


def test_topk_finds_the_copied_labels():
    # rótulos 3..7 copiam (com ruído) o rótulo base (índice % 3); com k = 1, o par escolhido é o base
    L = 8
    s = _feed(PairSelector(L, mode="topk", k=1, seed=1), L)
    for j in range(3, L):
        assert s.active[(j - 3) % 3, j]


def test_topk_calendar_periodic_and_on_drift():
    L = 6
    s = PairSelector(L, mode="topk", k=2, reselect_every=100, seed=1)
    rng = np.random.default_rng(0)
    for t in range(1, 351):
        s.observe((rng.random(L) < 0.4).astype(int))
        s.step(t, [0] if t == 150 else [])
    assert [t for t, _ in s.history] == [100, 150, 200, 300]


def test_random_selects_once():
    L = 6
    s = _feed(PairSelector(L, mode="random", k=2, seed=1), L, n=800)
    assert len(s.history) == 1 and s.history[0][0] == 100


def test_all_has_every_pair_and_never_reselects():
    L = 5
    s = _feed(PairSelector(L, mode="all"), L, n=300)
    assert s.active.sum() == L * (L - 1) and not s.history


def test_placebo_uses_same_pairs_as_random():
    rng = np.random.default_rng(0)
    L = 4
    cfg = LearnerConfig(poisson_mode="random", seed=1)
    m_rand = BRPWMarlene(L, cfg, selector=PairSelector(L, mode="random", k=1, seed=1))
    m_plac = BRPWMarlene(L, cfg, selector=PairSelector(L, mode="random", k=1, seed=1), placebo=True)
    for _ in range(150):
        x = {i: float(v) for i, v in enumerate(rng.normal(size=3))}
        y = (rng.random(L) < 0.4).astype(int)
        for m in (m_rand, m_plac):
            m.predict(x)
            m.learn(x, y)
    assert np.array_equal(m_rand.selector.active, m_plac.selector.active)
    assert m_plac.selector.active.sum() == L


def _calendar(sel, L, n=350, drift_at=150):
    rng = np.random.default_rng(0)
    for t in range(1, n + 1):
        sel.observe((rng.random(L) < 0.4).astype(int))
        sel.step(t, [0] if t == drift_at else [])
    return [t for t, _ in sel.history]


def test_topk_static_selects_once_by_phi():
    # controle: mesmo critério do top-k, calendário do aleatório
    L = 8
    s = _feed(PairSelector(L, mode="topk", k=1, seed=1, reselect=False), L, n=800)
    assert len(s.history) == 1 and s.history[0][0] == 100
    assert _calendar(PairSelector(6, mode="topk", k=2, seed=1, reselect=False), 6) == [100]


def test_random_resample_follows_topk_calendar():
    # controle: mesmo critério do aleatório, calendário do top-k
    L = 6
    s = PairSelector(L, mode="random", k=2, seed=1, reselect=True)
    assert _calendar(s, L) == [100, 150, 200, 300]
    acts = [a for _, a in s.history]
    assert any(not np.array_equal(acts[0], a) for a in acts[1:])  # o sorteio muda
    for a in acts:
        assert np.all(a.sum(axis=0) == 2) and not np.any(np.diag(a))


def test_default_calendars_unchanged():
    assert _calendar(PairSelector(6, mode="topk", k=2, seed=1), 6) == [100, 150, 200, 300]
    assert _calendar(PairSelector(6, mode="random", k=2, seed=1), 6) == [100]
    a = PairSelector(6, mode="random", k=2, seed=1)
    b = PairSelector(6, mode="random", k=2, seed=1, reselect=False)
    _calendar(a, 6), _calendar(b, 6)
    np.testing.assert_array_equal(a.active, b.active)
