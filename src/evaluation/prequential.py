"""Avaliação prequential (testa e depois treina) para os modelos MARLENE."""

from __future__ import annotations

import time

import numpy as np

from .metrics import summarize


def run_prequential(model, X: np.ndarray, Y: np.ndarray, window: int,
                    track_every: int = 50, progress: bool = False) -> dict:
    """Executa o protocolo prequential.

    Retorna predições, métricas resumidas, tempo e séries de diagnóstico.
    """
    N, L = Y.shape
    preds = np.zeros((N, L), dtype=np.int8)
    n_learners, n_active, n_pairs, t_track = [], [], [], []
    xs = [dict(enumerate(row)) for row in X]
    t0 = time.perf_counter()
    for t in range(N):
        x = xs[t]
        preds[t] = model.predict(x)
        model.learn(x, Y[t])
        if t % track_every == 0 or t == N - 1:
            t_track.append(t)
            n_learners.append(model.n_learners())
            n_active.append(model.n_active_dlearners() if hasattr(model, "n_active_dlearners") else 0)
            sel = getattr(model, "selector", None)
            n_pairs.append(int(sel.active.sum()) if sel is not None else 0)
        if progress and t % 500 == 0:
            print(f"  t={t}/{N}  {time.perf_counter() - t0:.1f}s  learners={model.n_learners()}", flush=True)
    elapsed = time.perf_counter() - t0
    out = {
        "metrics": summarize(Y, preds, window),
        "time_s": elapsed,
        "preds": preds,
        "track": {"t": t_track, "n_learners": n_learners, "n_active_dlearners": n_active,
                  "n_active_pairs": n_pairs},
    }
    return out
