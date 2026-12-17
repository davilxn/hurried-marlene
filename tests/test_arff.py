"""Leitor ARFF/MEKA: formato denso, esparso e a vírgula final gravada pelo MOA."""

import numpy as np

from streams.arff import load_meka_arff

HEADER = """@relation 'teste: -C 2'
@attribute l0 {0,1}
@attribute l1 {0,1}
@attribute a0 numeric
@attribute a1 numeric
@data
"""


def _write(tmp_path, body, name="t.arff"):
    f = tmp_path / name
    f.write_text(HEADER + body, encoding="utf-8")
    return f


def test_dense(tmp_path):
    X, Y, names = load_meka_arff(_write(tmp_path, "1,0,0.5,2.0\n0,1,1.5,-3.0\n"))
    np.testing.assert_array_equal(Y, [[1, 0], [0, 1]])
    np.testing.assert_allclose(X, [[0.5, 2.0], [1.5, -3.0]])
    assert names == ["a0", "a1"]


def test_trailing_comma_reads_like_without(tmp_path):
    com = load_meka_arff(_write(tmp_path, "1,0,0.5,2.0,\n0,1,1.5,-3.0,\n", "com.arff"))
    sem = load_meka_arff(_write(tmp_path, "1,0,0.5,2.0\n0,1,1.5,-3.0\n", "sem.arff"))
    np.testing.assert_array_equal(com[0], sem[0])
    np.testing.assert_array_equal(com[1], sem[1])


def test_sparse(tmp_path):
    X, Y, _ = load_meka_arff(_write(tmp_path, "{0 1,3 4.5}\n{1 1,2 0.25}\n"))
    np.testing.assert_array_equal(Y, [[1, 0], [0, 1]])
    np.testing.assert_allclose(X, [[0.0, 4.5], [0.25, 0.0]])
