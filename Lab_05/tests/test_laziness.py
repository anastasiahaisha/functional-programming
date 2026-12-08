"""Тести лінивості: обчислюється рівно стільки, скільки запитано."""

from collections.abc import Iterator
from itertools import count

from streams import drop, primes_trial_division, sliding_window, take


class Counting:
    """Нескінченне джерело, що рахує, скільки елементів з нього взяли."""

    def __init__(self) -> None:
        self.pulled = 0

    def __iter__(self) -> Iterator[int]:
        for n in count(1):
            self.pulled += 1
            yield n


def test_creation_pulls_nothing() -> None:
    src = Counting()
    windows = sliding_window(src, 3)
    dropped = drop(0, src)
    assert src.pulled == 0
    del windows, dropped


def test_take_pulls_exactly_n() -> None:
    src = Counting()
    assert take(5, src) == [1, 2, 3, 4, 5]
    assert src.pulled == 5


def test_drop_pulls_exactly_n_then_lazy() -> None:
    src = Counting()
    rest = drop(7, src)
    assert src.pulled == 7
    assert take(2, rest) == [8, 9]
    assert src.pulled == 9


def test_sliding_window_pulls_k_plus_windows_minus_one() -> None:
    src = Counting()
    assert take(3, sliding_window(src, 4)) == [(1, 2, 3, 4), (2, 3, 4, 5), (3, 4, 5, 6)]
    assert src.pulled == 6  # 4 для першого вікна + 2 для наступних


def test_primes_pull_only_needed_candidates() -> None:
    src = Counting()
    candidates = (n for n in src if n >= 2)
    primes = take(5, primes_trial_division(candidates))  # 2, 3, 5, 7, 11
    assert primes == [2, 3, 5, 7, 11]
    assert src.pulled == 11  # дійшли лише до числа 11, далі не рахували
