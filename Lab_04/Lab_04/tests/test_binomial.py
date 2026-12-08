import math

import pytest

from algorithms import (
    binomial,
    binomial_iter,
    binomial_naive,
    binomial_via_factorial,
)


def test_known_values() -> None:
    assert binomial(5, 2) == 10
    assert binomial(10, 3) == 120
    assert binomial(6, 3) == 20


def test_edge_cases() -> None:
    assert binomial(0, 0) == 1
    assert binomial(7, 0) == 1
    assert binomial(7, 7) == 1
    assert binomial(7, 1) == 7


@pytest.mark.parametrize("n", range(15))
def test_matches_math_comb_for_all_k(n: int) -> None:
    for k in range(n + 1):
        expected = math.comb(n, k)
        assert binomial(n, k) == expected
        assert binomial_naive(n, k) == expected
        assert binomial_iter(n, k) == expected
        assert binomial_via_factorial(n, k) == expected


def test_symmetry_and_pascal_rule() -> None:
    for n in range(1, 25):
        for k in range(1, n):
            assert binomial(n, k) == binomial(n, n - k)
            assert binomial(n, k) == binomial(n - 1, k - 1) + binomial(n - 1, k)


def test_row_sum_is_power_of_two() -> None:
    for n in range(20):
        assert sum(binomial(n, k) for k in range(n + 1)) == 2**n


def test_invalid_arguments() -> None:
    for fn in (binomial, binomial_naive, binomial_iter):
        with pytest.raises(ValueError):
            fn(3, 5)
        with pytest.raises(ValueError):
            fn(-1, 0)
        with pytest.raises(ValueError):
            fn(3, -1)
    with pytest.raises(TypeError):
        binomial(3.0, 1)


def test_lru_cache_info_and_clear() -> None:
    binomial.cache_clear()
    assert binomial.cache_info().currsize == 0
    binomial(20, 10)
    info = binomial.cache_info()
    assert info.currsize > 0 and info.hits > 0
    hits_before = info.hits
    binomial(20, 10)  # той самий виклик -> з кешу
    assert binomial.cache_info().hits == hits_before + 1
    binomial.cache_clear()
    assert binomial.cache_info().currsize == 0


def test_large_n_iterative_safe_recursive_overflows() -> None:
    assert binomial_iter(5000, 2500) == math.comb(5000, 2500)
    binomial.cache_clear()
    with pytest.raises(RecursionError):
        binomial(5000, 2500)
    binomial.cache_clear()
