"""Reprodução de java.util.Random e de moa.core.MiscUtils.poisson.

No código Java oficial, cada chamada de reamostragem cria `new Random(seed)`
com a mesma semente, de modo que o valor de Poisson sorteado é uma função
determinística de lambda. Este módulo permite reproduzir esse comportamento
exatamente (modo "java" do SubLearner).
"""

from __future__ import annotations

import math

_MULT = 0x5DEECE66D
_ADD = 0xB
_MASK = (1 << 48) - 1


class JavaRandom:
    """Gerador congruencial linear idêntico ao java.util.Random."""

    def __init__(self, seed: int):
        self._seed = (seed ^ _MULT) & _MASK
        self._next_gaussian: float | None = None

    def _next(self, bits: int) -> int:
        self._seed = (self._seed * _MULT + _ADD) & _MASK
        r = self._seed >> (48 - bits)
        # conversão para int com sinal de 32 bits (como no Java)
        if r & (1 << 31):
            r -= 1 << 32
        return r

    def next_double(self) -> float:
        return ((self._next(26) << 27) + self._next(27)) * (2.0 ** -53)

    def next_gaussian(self) -> float:
        if self._next_gaussian is not None:
            g, self._next_gaussian = self._next_gaussian, None
            return g
        while True:
            v1 = 2 * self.next_double() - 1
            v2 = 2 * self.next_double() - 1
            s = v1 * v1 + v2 * v2
            if 0 < s < 1:
                break
        mult = math.sqrt(-2 * math.log(s) / s)
        self._next_gaussian = v2 * mult
        return v1 * mult


def moa_poisson(lam: float, rnd: JavaRandom) -> int:
    """Cópia de moa.core.MiscUtils.poisson(lambda, Random)."""
    if lam < 100.0:
        product = 1.0
        total = 1.0
        threshold = rnd.next_double() * math.exp(lam)
        i = 1
        max_i = max(100, 10 * int(math.ceil(lam)))
        while i < max_i and total <= threshold:
            product *= lam / i
            total += product
            i += 1
        return i - 1
    x = lam + math.sqrt(lam) * rnd.next_gaussian()
    if x < 0.0:
        return 0
    return int(math.floor(x))


def java_poisson_fresh(lam: float, seed: int) -> int:
    """Poisson com `new Random(seed)` recriado a cada chamada (comportamento do Java oficial)."""
    return moa_poisson(lam, JavaRandom(seed))
