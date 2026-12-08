import math

import pytest

from streams import (
    first_n_primes,
    nth_prime,
    prime_gaps,
    prime_prefix_sums,
    prime_windows,
    primes_below,
    primes_trial_division,
    take,
    twin_primes,
)

FIRST_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79]


def is_prime(n: int) -> bool:
    return n >= 2 and all(n % d for d in range(2, math.isqrt(n) + 1))


def test_first_primes() -> None:
    assert first_n_primes(len(FIRST_PRIMES)) == FIRST_PRIMES
    assert take(len(FIRST_PRIMES), primes_trial_division()) == FIRST_PRIMES


def test_n_zero_and_one() -> None:
    assert first_n_primes(0) == []
    assert first_n_primes(1) == [2]
    with pytest.raises(ValueError):
        first_n_primes(-1)


def test_sieve_matches_brute_force() -> None:
    expected = [n for n in range(2, 3000) if is_prime(n)]
    assert list(primes_below(3000)) == expected


def test_both_implementations_agree() -> None:
    assert first_n_primes(300) == take(300, primes_trial_division())


def test_trial_division_ignores_numbers_below_two() -> None:
    assert list(primes_trial_division([-3, 0, 1, 2, 3, 4, 5])) == [2, 3, 5]
    assert list(primes_trial_division([])) == []  # порожнє джерело


def test_known_nth_primes() -> None:
    assert nth_prime(1) == 2
    assert nth_prime(100) == 541
    assert nth_prime(1000) == 7919
    with pytest.raises(ValueError):
        nth_prime(0)


def test_primes_below_edge_cases() -> None:
    assert list(primes_below(2)) == []
    assert list(primes_below(3)) == [2]
    assert list(primes_below(50)) == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]


def test_prime_windows() -> None:
    assert take(4, prime_windows(2)) == [(2, 3), (3, 5), (5, 7), (7, 11)]
    assert take(3, prime_windows(3)) == [(2, 3, 5), (3, 5, 7), (5, 7, 11)]
    with pytest.raises(ValueError):
        prime_windows(0)


def test_prime_gaps_and_twins() -> None:
    assert take(10, prime_gaps()) == [1, 2, 2, 4, 2, 4, 2, 4, 6, 2]
    assert take(5, twin_primes()) == [(3, 5), (5, 7), (11, 13), (17, 19), (29, 31)]


def test_prefix_sums() -> None:
    assert take(10, prime_prefix_sums()) == [2, 5, 10, 17, 28, 41, 58, 77, 100, 129]
