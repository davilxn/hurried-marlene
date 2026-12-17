"""Leitura de datasets multi-rótulo em ARFF no formato do MEKA (rótulos primeiro, `-C n`)."""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np


def load_meka_arff(path: str | Path) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """Retorna (X, Y, nomes dos atributos). Suporta ARFF denso e esparso."""
    text = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    n_labels = None
    attrs: list[str] = []
    data_start = None
    for idx, line in enumerate(text):
        s = line.strip()
        low = s.lower()
        if low.startswith("@relation"):
            m = re.search(r"-C\s+(-?\d+)", s)
            if m:
                n_labels = int(m.group(1))
        elif low.startswith("@attribute"):
            attrs.append(s.split()[1].strip("'\""))
        elif low.startswith("@data"):
            data_start = idx + 1
            break
    if n_labels is None or n_labels <= 0 or data_start is None:
        raise ValueError(f"Cabeçalho MEKA inválido (precisa de '-C n' com n > 0): {path}")

    n_attr = len(attrs)
    rows = []
    for line in text[data_start:]:
        s = line.strip()
        if not s or s.startswith("%"):
            continue
        if s.startswith("{"):
            row = np.zeros(n_attr)
            body = s.strip("{}").strip()
            if body:
                for item in body.split(","):
                    k, v = item.strip().split(None, 1)
                    row[int(k)] = float(v)
            rows.append(row)
        else:
            parts = s.split(",")
            if len(parts) == n_attr + 1 and parts[-1].strip() == "":
                parts.pop()  # o WriteStreamToARFFFile do MOA grava uma vírgula sobrando no fim da linha
            rows.append(np.array([float(v) for v in parts]))
    M = np.vstack(rows)
    Y = M[:, :n_labels].astype(int)
    X = M[:, n_labels:]
    return X, Y, attrs[n_labels:]
