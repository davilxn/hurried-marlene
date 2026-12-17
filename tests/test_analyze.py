"""Testes da estatística do experiments/analyze.py, com casos calculados à mão."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
from analyze import DELTA, classify, holm, verdict  # noqa: E402


def test_holm_hand_example():
    # p ordenados 0,01 < 0,02 < 0,04: 3·0,01 = 0,03; 2·0,02 = 0,04; 1·0,04 = 0,04
    p = np.array([0.04, 0.01, 0.02])
    assert np.allclose(holm(p), [0.04, 0.03, 0.04])


def test_holm_monotone_and_capped():
    # menor p: 2·0,2 = 0,4; maior: 1·0,3 = 0,3, que herda 0,4 (monotonia); 4·0,5 é limitado a 1
    assert np.allclose(holm(np.array([0.3, 0.2])), [0.4, 0.4])
    assert np.allclose(holm(np.array([0.5, 0.5, 0.5, 0.5])), [1, 1, 1, 1])


@pytest.mark.parametrize("lo,hi,p,expected", [
    (-0.005, 0.008, 0.9, "equivalente"),       # IC inteiro dentro de ±δ
    (0.002, 0.03, 0.01, "superior"),
    (0.002, 0.03, 0.2, "inconclusivo"),        # IC acima de 0, mas p de Holm não significativo
    (-0.03, -0.002, 0.01, "inferior"),
    (-0.02, 0.02, 0.5, "inconclusivo"),
    (-DELTA, 0.0, 0.5, "inconclusivo"),        # o limite ±δ é exclusivo
])
def test_verdict(lo, hi, p, expected):
    assert verdict(lo, hi, p) == expected


@pytest.mark.parametrize("v_br,v_brpw,expected", [
    ("inferior", "inferior", "abaixo do BR"),
    ("superior", "inferior", "entre BR e BRPW"),
    ("superior", "equivalente", "empata com o BRPW"),
    ("equivalente", "equivalente", "empata com o BRPW"),
    ("equivalente", "inferior", "empata com o BR"),
    ("superior", "superior", "acima do BRPW"),
    ("inconclusivo", "inconclusivo", "inconclusivo"),
])
def test_classify(v_br, v_brpw, expected):
    assert classify(v_br, v_brpw) == expected
