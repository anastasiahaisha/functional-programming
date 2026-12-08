import math

import pytest

from algorithms import factorial, factorial_acc, factorial_iter


@pytest.mark.parametrize("n", range(21))
def test_factorial_matches_math(n: int) -> None:
    assert factorial(n) == math.factorial(n)
    assert factorial_iter(n) == math.factorial(n)
    assert factorial_acc(n) == math.factorial(n)


def test_base_cases() -> None:
    assert factorial(0) == 1
    assert factorial(1) == 1


def test_negative_raises() -> None:
    for fn in (factorial, factorial_iter, factorial_acc):
        with pytest.raises(ValueError):
            fn(-1)


def test_non_int_raises() -> None:
    with pytest.raises(TypeError):
        factorial(2.5)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        factorial_iter(True)


def test_deep_recursion_fails_but_iteration_works() -> None:
    # У CPython немає TCO: ні factorial, ні псевдо-tail factorial_acc не рятують стек.
    with pytest.raises(RecursionError):
        factorial(10_000)
    with pytest.raises(RecursionError):
        factorial_acc(10_000)
    assert factorial_iter(10_000) == math.factorial(10_000)


def test_factorial_recurrence() -> None:
    for n in range(1, 30):
        assert factorial(n) == n * factorial(n - 1)
