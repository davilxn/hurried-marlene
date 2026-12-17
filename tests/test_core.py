"""Testes da matemática central (casos calculados à mão e referência escalar do Java)."""

import math

import numpy as np
import pytest

from evaluation.metrics import labelset_gmean_per_example, macro_gmean, micro_gmean, sliding_window_series, confusion
from marlene.ddm_oci import DDMOCI, DDMOCIReconstructed, DRIFT, IN_CONTROL
from marlene.java_random import JavaRandom, java_poisson_fresh
from marlene.perf import PerfTable, calibrate, correction_weights
from marlene.selection import PhiTracker


# --- java.util.Random -------------------------------------------------------

def test_java_random_matches_jdk():
    # valores conhecidos de new Random(seed).nextDouble() no JDK
    assert JavaRandom(0).next_double() == pytest.approx(0.730967787376657, abs=1e-15)
    assert JavaRandom(42).next_double() == pytest.approx(0.7275636800328681, abs=1e-15)


def test_java_poisson_is_deterministic_per_lambda():
    assert java_poisson_fresh(1.0, 1) == java_poisson_fresh(1.0, 1)
    # u = 0.7308781907032909 (seed 1); limiar = u * e = 1.98676 -> k = 1
    assert java_poisson_fresh(1.0, 1) == 1


# --- calibração -------------------------------------------------------------

def test_correction_weights_balanced():
    tpw, fpw, tnw, fnw = correction_weights(3, 1, 4, 2)
    # n=10, positivos=5, negativos=5 -> fatores iguais (2): PPV=3/4, NPV=4/6
    assert tpw == pytest.approx(0.75)
    assert fpw == pytest.approx(0.25)
    assert tnw == pytest.approx(2 / 3)
    assert fnw == pytest.approx(1 / 3)


def test_correction_weights_imbalanced():
    # tp=1 fn=1 fp=2 tn=6: c_pos = 10/2 = 5, c_neg = 10/8 = 1.25
    tpw, fpw, tnw, fnw = correction_weights(1, 2, 6, 1)
    assert tpw == pytest.approx(5 / 7.5)   # 1*5 / (1*5 + 2*1.25)
    assert fpw == pytest.approx(2.5 / 7.5)
    assert tnw == pytest.approx(7.5 / 12.5)  # 6*1.25 / (6*1.25 + 1*5)
    assert fnw == pytest.approx(5 / 12.5)


def test_correction_weights_zero_counts():
    assert all(float(w) == 0.0 for w in correction_weights(0, 0, 0, 0))


def test_calibrate_hand_case():
    p_neg, p_pos = calibrate(3, 1, 4, 2, 0.2, 0.8)
    assert p_neg == pytest.approx(0.2 * 2 / 3 + 0.8 * 0.25)
    assert p_pos == pytest.approx(0.2 * 1 / 3 + 0.8 * 0.75)


# --- atualização de pesos: referência escalar fiel ao Java ---------------------

class JavaLPerf:
    """Tradução linha a linha de LPerformance.java (para comparação)."""

    def __init__(self, tp=0, fp=0, tn=0, fn=0):
        self.tp, self.fp, self.tn, self.fn = tp, fp, tn, fn
        self.lsc = self.lsw = self.a = 0.0

    def corrs(self):
        n = self.tp + self.fp + self.tn + self.fn
        neg = 1 if (self.fp + self.tn) == 0 else n / (self.fp + self.tn)
        pos = 1 if (self.tp + self.fn) == 0 else n / (self.tp + self.fn)
        return neg, pos

    def w(self):
        neg, pos = self.corrs()
        f = lambda a, b: 0 if a == 0 else a / (a + b)
        return (f(self.tp * pos, self.fp * neg), f(self.fp * neg, self.tp * pos),
                f(self.tn * neg, self.fn * pos), f(self.fn * pos, self.tn * neg))

    def update(self, sw, sc, vote1, vote2, y):
        yp = 1 if vote1[1] > vote1[0] else 0
        ex = 0 if sc == 0 else sw / sc
        x = 0 if sc == 0 else vote2[y] / sc
        yy = 0 if sw == 0 else vote2[1 - y] / sw
        self.lsc += ex * x
        self.lsw += ex * yy
        self.a = 0 if self.lsc + self.lsw == 0 else self.lsc / (self.lsw + self.lsc)
        if yp == 1 and y == 1: self.tp += 1
        elif yp == 1 and y == 0: self.fp += 1
        elif yp == 0 and y == 1: self.fn += 1
        else: self.tn += 1


@pytest.mark.parametrize("bug", [False, True])
def test_perf_update_matches_java_reference(bug):
    rng = np.random.default_rng(0)
    H, M, steps = 5, 3, 40
    table = PerfTable(M)
    for _ in range(H):
        table.add_row()
    ref = [[JavaLPerf() for _ in range(M)] for _ in range(H)]
    for _ in range(steps):
        p1 = rng.random((H, M))
        v0, v1 = 1 - p1, p1
        y = rng.integers(0, 2, M)
        # referência escalar
        res = np.zeros((H, M, 2))
        for h in range(H):
            for m in range(M):
                tpw, fpw, tnw, fnw = ref[h][m].w()
                res[h, m] = [v0[h, m] * tnw + v1[h, m] * fpw, v0[h, m] * fnw + v1[h, m] * tpw]
        S = res.sum(0)
        for h in range(H):
            for m in range(M):
                sc, sw = S[m, y[m]], S[m, 1 - y[m]]
                vote2 = [res[h, m, 1], 0.0] if bug else res[h, m]
                ref[h][m].update(sw, sc, [v0[h, m], v1[h, m]], vote2, int(y[m]))
        table.update(v0, v1, y, faithful_pw_bug=bug)
    for h in range(H):
        for m in range(M):
            assert table.a[h, m] == pytest.approx(ref[h][m].a, abs=1e-12)
            assert table.tp[h, m] == ref[h][m].tp
            assert table.lsc[h, m] == pytest.approx(ref[h][m].lsc, abs=1e-12)


def test_perf_update_hand_case():
    t = PerfTable(1)
    t.add_row(); t.add_row()
    t._tp[:2, 0] = [3, 1]; t._fp[:2, 0] = [1, 2]; t._tn[:2, 0] = [4, 6]; t._fn[:2, 0] = [2, 1]
    v1 = np.array([[0.8], [0.4]])
    t.update(1 - v1, v1, np.array([1]))
    p_pos = np.array([0.2 / 3 + 0.8 * 0.75, 0.6 * 0.4 + 0.4 * (2 / 3)])
    p_neg = np.array([0.2 * 2 / 3 + 0.8 * 0.25, 0.6 * 0.6 + 0.4 * (1 / 3)])
    sc, sw = p_pos.sum(), p_neg.sum()
    lsc = (sw / sc) * p_pos / sc
    lsw = (sw / sc) * p_neg / sw
    assert t.a[:, 0] == pytest.approx(lsc / (lsc + lsw))
    assert t.tp[:, 0].tolist() == [4, 1]   # voto 0.8 -> acerto
    assert t.fn[:, 0].tolist() == [2, 2]   # voto 0.4 -> falso negativo


def test_reset_column():
    t = PerfTable(2)
    t.add_row()
    t._tp[0] = [5, 5]
    t.reset_column(1)
    assert t.tp[0].tolist() == [5, 0]


# --- métricas ---------------------------------------------------------------

def test_gmeans_hand_case():
    Y = np.array([[1, 0], [0, 0], [1, 1], [0, 1]])
    P = np.array([[1, 0], [1, 0], [0, 1], [0, 0]])
    tp, fp, tn, fn = confusion(Y, P)
    # rótulo 0: recall 1/2, spec 1/2 -> 0.5; rótulo 1: recall 1/2, spec 2/2 -> sqrt(.5)
    assert macro_gmean(tp, fp, tn, fn) == pytest.approx((0.5 + math.sqrt(0.5)) / 2)
    # micro: TP=2 FN=2 TN=3 FP=1 -> sqrt(0.5 * 0.75)
    assert micro_gmean(tp, fp, tn, fn) == pytest.approx(math.sqrt(0.5 * 0.75))


def test_labelset_gmean():
    y = np.array([[1, 0, 1, 0], [1, 1, 0, 0]])
    p = np.array([[1, 0, 0, 1], [1, 1, 0, 0]])
    assert labelset_gmean_per_example(y, p).tolist() == pytest.approx([0.5, 1.0])


def test_sliding_window_matches_bruteforce():
    rng = np.random.default_rng(3)
    Y = rng.integers(0, 2, (60, 4))
    P = rng.integers(0, 2, (60, 4))
    s = sliding_window_series(Y, P, 10)
    for t in [0, 5, 9, 10, 33, 59]:
        a = max(0, t + 1 - 10)
        tp, fp, tn, fn = confusion(Y[a:t + 1], P[a:t + 1])
        assert s["macro"][t] == pytest.approx(macro_gmean(tp, fp, tn, fn))
        assert s["micro"][t] == pytest.approx(micro_gmean(tp, fp, tn, fn))
        assert s["ls"][t] == pytest.approx(labelset_gmean_per_example(Y[a:t + 1], P[a:t + 1]).mean())


# --- DDM-OCI e phi -------------------------------------------------------------

def test_ddm_oci_reconstructed_detects_minority_recall_drop():
    det = DDMOCIReconstructed()
    rng = np.random.default_rng(1)
    levels = []
    for t in range(3000):
        y = int(rng.random() < 0.2)
        correct = (rng.random() < 0.95) if t < 1500 else (y == 0)  # depois de 1500 erra todo positivo
        levels.append(det.update(correct, y))
    assert DRIFT in levels[1500:1600]


def test_phi_tracker():
    tr = PhiTracker(3, decay=1.0)
    rng = np.random.default_rng(0)
    for _ in range(2000):
        a = int(rng.random() < 0.4)
        tr.update([a, a, int(rng.random() < 0.5)])
    phi = tr.phi()
    assert phi[0, 1] == pytest.approx(1.0)
    assert abs(phi[0, 2]) < 0.1


def test_ddm_oci_moa_first_step_matches_java():
    # 1º exemplo: y = 1, acerto. Java: classSize = [0,99*0,5, 0,99*0,5 + 1], b = [1,495, 1,495]
    det = DDMOCI()
    assert det.update(True, 1) == IN_CONTROL
    assert det.class_size_est == pytest.approx([0.495, 1.495])
    assert det.class_size_b == pytest.approx([1.495, 1.495])
    assert det._minority() == 0
    assert det.recall_est == [0.0, 1.0] and det.recall_b == [0.0, 1.0]


def test_ddm_oci_moa_recall_statistic():
    det = DDMOCI()
    # classe 1 minoritária; 3 acertos e 1 erro na classe 1
    seq = [(True, 0)] * 10 + [(True, 1), (False, 1), (True, 1), (True, 1)]
    for c, y in seq:
        det.update(c, y)
    f = 0.999
    est = ((1 * f + 0) * f + 1) * f + 1
    b = ((1 * f + 1) * f + 1) * f + 1
    assert det._minority() == 1
    assert det.recall_est[1] / det.recall_b[1] == pytest.approx(est / b)


def test_ddm_oci_moa_detects_minority_recall_drop():
    det = DDMOCI()
    rng = np.random.default_rng(1)
    levels = []
    for t in range(4000):
        y = int(rng.random() < 0.2)
        correct = (rng.random() < 0.9) if t < 2000 else (y == 0)
        levels.append(det.update(correct, y))
    first = next(t for t, l in enumerate(levels) if l == DRIFT and t >= 2000)
    # com fadingFactor 0,999 a revocação tem memória longa: o atraso é de algumas centenas de exemplos
    assert 2000 < first < 2800


def test_ddm_oci_moa_few_false_alarms_when_stationary():
    det = DDMOCI()
    rng = np.random.default_rng(2)
    drifts = 0
    for t in range(5000):
        y = int(rng.random() < 0.2)
        drifts += det.update(rng.random() < 0.85, y) == DRIFT
    assert drifts <= 3


def test_ddm_oci_moa_perfect_recall_signals_drift_like_java():
    # peculiaridade do Java: com revocação exatamente 1, s = 0 e p - s <= p_max - 3*s_max vale (1 <= 1)
    det = DDMOCI()
    levels = [det.update(True, int(t % 5 == 0)) for t in range(40)]
    assert DRIFT in levels
