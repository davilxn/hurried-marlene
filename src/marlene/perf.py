"""Matemática central do MARLENE: calibração PPV/NPV e ponderação dos sub-classificadores.

Tudo é vetorizado. As tabelas de desempenho têm forma (H, M): H
sub-classificadores x M alvos (rótulos para o BR, dependências para o PW).
Reproduz learners/LPerformance.java (ver reports/implementacao.md, seção 5).
"""

from __future__ import annotations

import numpy as np


def _safe_div(num: np.ndarray, den: np.ndarray) -> np.ndarray:
    """num/den, com 0 onde num == 0 (convenção do Java: `x == 0 ? 0 : x/y`)."""
    out = np.zeros(np.broadcast(num, den).shape, dtype=float)
    np.divide(num, den, out=out, where=(num != 0) & (den != 0))
    return out


def correction_weights(tp, fp, tn, fn):
    """Retorna (TPW, FPW, TNW, FNW) com os fatores de correção de classe."""
    tp, fp, tn, fn = (np.asarray(a, dtype=float) for a in (tp, fp, tn, fn))
    n = tp + fp + tn + fn
    pos = tp + fn
    neg = fp + tn
    c_pos = np.where(pos > 0, n / np.where(pos > 0, pos, 1.0), 1.0)
    c_neg = np.where(neg > 0, n / np.where(neg > 0, neg, 1.0), 1.0)
    tp_c, fp_c, tn_c, fn_c = tp * c_pos, fp * c_neg, tn * c_neg, fn * c_pos
    tpw = _safe_div(tp_c, tp_c + fp_c)
    fpw = _safe_div(fp_c, tp_c + fp_c)
    tnw = _safe_div(tn_c, tn_c + fn_c)
    fnw = _safe_div(fn_c, tn_c + fn_c)
    return tpw, fpw, tnw, fnw


def calibrate(tp, fp, tn, fn, v0, v1):
    """Voto calibrado (P_neg, P_pos) a partir do voto bruto [v0, v1].

    v0, v1 devem ser broadcastáveis para a forma das contagens.
    """
    tpw, fpw, tnw, fnw = correction_weights(tp, fp, tn, fn)
    p_neg = v0 * tnw + v1 * fpw
    p_pos = v0 * fnw + v1 * tpw
    return p_neg, p_pos


class PerfTable:
    """Indicadores de desempenho de H sub-classificadores em M alvos (crescimento dinâmico)."""

    FIELDS = ("tp", "fp", "tn", "fn", "lsc", "lsw", "a")

    def __init__(self, n_targets: int, capacity: int = 64):
        self.m = n_targets
        self.h = 0
        for f in self.FIELDS:
            setattr(self, "_" + f, np.zeros((capacity, n_targets)))

    def add_row(self) -> int:
        cap = self._tp.shape[0]
        if self.h == cap:
            for f in self.FIELDS:
                old = getattr(self, "_" + f)
                new = np.zeros((cap * 2, self.m))
                new[:cap] = old
                setattr(self, "_" + f, new)
        self.h += 1
        return self.h - 1

    def __getattr__(self, name):
        if name in PerfTable.FIELDS:
            return getattr(self, "_" + name)[: self.h]
        raise AttributeError(name)

    def reset_column(self, j) -> None:
        for f in self.FIELDS:
            getattr(self, "_" + f)[:, j] = 0.0

    # --- cálculo -----------------------------------------------------------

    def weighted_vote(self, v0, v1, rows=None, cols=None):
        """Soma sobre os sub-classificadores de a * [P_neg, P_pos]; retorna (neg, pos) por alvo."""
        rows = np.arange(self.h) if rows is None else np.asarray(rows)
        cols = np.arange(self.m) if cols is None else np.asarray(cols)
        if rows.size == 0 or cols.size == 0:
            z = np.zeros(cols.size)
            return z, z.copy()
        ix = np.ix_(rows, cols)
        tp, fp, tn, fn, a = (getattr(self, "_" + f)[ix] for f in ("tp", "fp", "tn", "fn", "a"))
        p_neg, p_pos = calibrate(tp, fp, tn, fn, v0, v1)
        return (a * p_neg).sum(axis=0), (a * p_pos).sum(axis=0)

    def update(self, v0, v1, y, rows=None, cols=None, faithful_pw_bug: bool = False) -> None:
        """Atualiza lambda_sc, lambda_sw, a e as contagens (LPerformance.update).

        v0, v1: votos brutos, forma (h_sel, m_sel) ou broadcastável.
        y: classe verdadeira de cada alvo, forma (m_sel,).
        rows, cols: índices (arrays) da submatriz a atualizar; None = todos.
        faithful_pw_bug: reproduz o bug do BRPWMarlene.java, em que o voto
            calibrado salvo é [P_pos, 0] em vez de [P_neg, P_pos].
        """
        rows = np.arange(self.h) if rows is None else np.asarray(rows)
        cols = np.arange(self.m) if cols is None else np.asarray(cols)
        if rows.size == 0 or cols.size == 0:
            return
        ix = np.ix_(rows, cols)
        y = np.asarray(y, dtype=int)
        tp, fp, tn, fn = (getattr(self, "_" + f)[ix] for f in ("tp", "fp", "tn", "fn"))
        v0 = np.broadcast_to(v0, tp.shape)
        v1 = np.broadcast_to(v1, tp.shape)
        p_neg, p_pos = calibrate(tp, fp, tn, fn, v0, v1)

        # massa total (não ponderada por a) na classe correta / errada
        s_neg = p_neg.sum(axis=0)
        s_pos = p_pos.sum(axis=0)
        sc = np.where(y == 1, s_pos, s_neg)
        sw = np.where(y == 1, s_neg, s_pos)

        if faithful_pw_bug:
            r0, r1 = p_pos, np.zeros_like(p_pos)
        else:
            r0, r1 = p_neg, p_pos
        r_c = np.where(y == 1, r1, r0)
        r_w = np.where(y == 1, r0, r1)

        w_ex = _safe_div(sw, sc)
        x_c = np.where(sc != 0, r_c / np.where(sc != 0, sc, 1.0), 0.0)
        x_w = np.where(sw != 0, r_w / np.where(sw != 0, sw, 1.0), 0.0)

        lsc = self._lsc[ix] + w_ex * x_c
        lsw = self._lsw[ix] + w_ex * x_w
        self._lsc[ix] = lsc
        self._lsw[ix] = lsw
        self._a[ix] = _safe_div(lsc, lsc + lsw)

        # contagens com o voto bruto (Utils.maxIndex: empate -> classe 0)
        yp = (v1 > v0).astype(int)
        yy = np.broadcast_to(y, yp.shape)
        self._tp[ix] = tp + ((yp == 1) & (yy == 1))
        self._fp[ix] = fp + ((yp == 1) & (yy == 0))
        self._fn[ix] = fn + ((yp == 0) & (yy == 1))
        self._tn[ix] = tn + ((yp == 0) & (yy == 0))
