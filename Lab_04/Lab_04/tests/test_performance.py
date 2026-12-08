"""Порівняння часу: naive vs lru_cache vs iterative; рекурсія vs цикл для факторіала.

Запуск: pytest -q --durations=5 -s
"""

import time
from collections.abc import Callable

from algorithms import binomial, binomial_iter, binomial_naive, factorial, factorial_iter


def _time(fn: Callable[[], int]) -> tuple[int, float]:
    start = time.perf_counter()
    value = fn()
    return value, time.perf_counter() - start


def test_memoization_speedup() -> None:
    binomial.cache_clear()
    v_naive, t_naive = _time(lambda: binomial_naive(22, 11))
    v_cached, t_cached = _time(lambda: binomial(22, 11))
    v_iter, t_iter = _time(lambda: binomial_iter(22, 11))
    print(f"\nC(22,11): naive={t_naive:.5f}s cached={t_cached:.6f}s iter={t_iter:.7f}s")
    assert v_naive == v_cached == v_iter == 705432
    assert t_cached < t_naive  # різниця на порядки
    binomial.cache_clear()


def test_factorial_recursive_vs_iterative_timing() -> None:
    n, repeats = 900, 200
    start = time.perf_counter()
    for _ in range(repeats):
        factorial(n)
    t_rec = time.perf_counter() - start
    start = time.perf_counter()
    for _ in range(repeats):
        factorial_iter(n)
    t_iter = time.perf_counter() - start
    print(f"\nfactorial({n}) x{repeats}: recursive={t_rec:.4f}s iterative={t_iter:.4f}s")
    assert factorial(n) == factorial_iter(n)
