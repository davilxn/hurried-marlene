"""Métricas G-Mean multi-rótulo, como em evaluation/Evaluation.java e SWEvaluation.java.

* Macro-G-Mean: média sobre os rótulos de sqrt(recall_pos * recall_neg).
* Micro-G-Mean: G-Mean com TP/FP/TN/FN somados sobre os rótulos.
* Label-set-G-Mean: para cada exemplo, G-Mean do seu vetor de rótulos
  (recall de positivos e de negativos dentro do exemplo; 0 se não há
  positivos ou não há negativos); média sobre os exemplos.

Avaliação em janela deslizante (SWEvaluation): a cada exemplo, as métricas
são calculadas sobre os últimos `window` exemplos; o valor reportado é a
média dessas séries ao longo de todo o stream.
"""

from __future__ import annotations

import numpy as np


def _ratio(num, den):
    num = np.asarray(num, dtype=float)
    den = np.asarray(den, dtype=float)
    out = np.zeros(np.broadcast(num, den).shape)
    np.divide(num, den, out=out, where=(num != 0) & (den != 0))
    return out


def confusion(y_true: np.ndarray, y_pred: np.ndarray):
    """Contagens por rótulo para matrizes (N, L)."""
    t, p = y_true.astype(bool), y_pred.astype(bool)
    tp = (t & p).sum(0)
    fp = (~t & p).sum(0)
    fn = (t & ~p).sum(0)
    tn = (~t & ~p).sum(0)
    return tp, fp, tn, fn


def macro_gmean(tp, fp, tn, fn) -> float:
    rec = _ratio(tp, tp + fn)
    spec = _ratio(tn, tn + fp)
    return float(np.mean(np.sqrt(rec * spec)))


def micro_gmean(tp, fp, tn, fn) -> float:
    TP, FP, TN, FN = (np.sum(a) for a in (tp, fp, tn, fn))
    # no Java um denominador 0 gera NaN; aqui usamos 0 (ver reports/implementacao.md, D7)
    return float(np.sqrt(_ratio(TP, TP + FN) * _ratio(TN, TN + FP)))


def labelset_gmean_per_example(y_true: np.ndarray, y_pred: np.ndarray) -> np.ndarray:
    t, p = y_true.astype(bool), y_pred.astype(bool)
    tp = (t & p).sum(1)
    fn = (t & ~p).sum(1)
    tn = (~t & ~p).sum(1)
    fp = (~t & p).sum(1)
    return np.sqrt(_ratio(tp, tp + fn) * _ratio(tn, tn + fp))


def sliding_window_series(y_true: np.ndarray, y_pred: np.ndarray, window: int) -> dict[str, np.ndarray]:
    """Séries de Macro, Micro e LS G-Mean em janela deslizante (uma por exemplo)."""
    N, L = y_true.shape
    t, p = y_true.astype(bool), y_pred.astype(bool)
    inc = {
        "tp": (t & p).astype(int),
        "fp": (~t & p).astype(int),
        "tn": (~t & ~p).astype(int),
        "fn": (t & ~p).astype(int),
    }
    cum = {k: np.vstack([np.zeros((1, L), int), np.cumsum(v, 0)]) for k, v in inc.items()}
    ends = np.arange(1, N + 1)
    starts = np.maximum(0, ends - window)
    win = {k: c[ends] - c[starts] for k, c in cum.items()}  # (N, L)

    rec = _ratio(win["tp"], win["tp"] + win["fn"])
    spec = _ratio(win["tn"], win["tn"] + win["fp"])
    macro = np.sqrt(rec * spec).mean(1)

    TP, FP, TN, FN = (win[k].sum(1) for k in ("tp", "fp", "tn", "fn"))
    micro = np.sqrt(_ratio(TP, TP + FN) * _ratio(TN, TN + FP))

    ls_ex = labelset_gmean_per_example(y_true, y_pred)
    cls = np.concatenate([[0.0], np.cumsum(ls_ex)])
    ls = (cls[ends] - cls[starts]) / (ends - starts)
    return {"macro": macro, "micro": micro, "ls": ls}


def summarize(y_true: np.ndarray, y_pred: np.ndarray, window: int) -> dict[str, float]:
    s = sliding_window_series(y_true, y_pred, window)
    return {f"{k}_gmean": float(v.mean()) for k, v in s.items()}
