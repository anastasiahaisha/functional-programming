"""Оболонка I/O: демонстрація та вимірювання часу. Логіка — в algorithms.py."""

import sys
import time
from collections.abc import Callable

from algorithms import (
    binomial,
    binomial_iter,
    binomial_naive,
    factorial,
    factorial_iter,
)


def timed(fn: Callable[[], int]) -> tuple[int, float]:
    start = time.perf_counter()
    value = fn()
    return value, time.perf_counter() - start


def main() -> None:
    print(f"Ліміт рекурсії CPython: {sys.getrecursionlimit()}")
    print(f"factorial(10) = {factorial(10)}, factorial_iter(10) = {factorial_iter(10)}")
    try:
        factorial(5000)
    except RecursionError:
        print(
            f"factorial(5000): RecursionError, а factorial_iter(5000) має "
            f"{factorial_iter(5000).bit_length()} біт"
        )

    print("\nC(n, n//2): naive vs lru_cache vs iterative")
    print(f"{'n':>4} {'naive, c':>10} {'cached, c':>10} {'iter, c':>10}")
    for n in (16, 20, 22):
        binomial.cache_clear()
        v1, t1 = timed(lambda n=n: binomial_naive(n, n // 2))  # type: ignore[misc]
        v2, t2 = timed(lambda n=n: binomial(n, n // 2))  # type: ignore[misc]
        v3, t3 = timed(lambda n=n: binomial_iter(n, n // 2))  # type: ignore[misc]
        assert v1 == v2 == v3
        print(f"{n:>4} {t1:>10.5f} {t2:>10.5f} {t3:>10.6f}")
    print("cache_info:", binomial.cache_info())
    binomial.cache_clear()
    print("після cache_clear:", binomial.cache_info())


if __name__ == "__main__":
    main()
