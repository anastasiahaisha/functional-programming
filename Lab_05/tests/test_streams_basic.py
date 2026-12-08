from itertools import count

import pytest

from streams import drop, naturals, sliding_window, take


def test_naturals() -> None:
    assert take(5, naturals()) == [1, 2, 3, 4, 5]
    assert take(3, naturals(10)) == [10, 11, 12]


def test_take_edge_cases() -> None:
    assert take(0, count(1)) == []
    assert take(5, []) == []
    assert take(10, [1, 2]) == [1, 2]
    with pytest.raises(ValueError):
        take(-1, [1])


def test_take_advances_shared_iterator() -> None:
    xs = count(1)
    assert take(5, xs) == [1, 2, 3, 4, 5]
    assert take(3, xs) == [6, 7, 8]


def test_drop() -> None:
    assert take(3, drop(10, count(0))) == [10, 11, 12]
    assert list(drop(0, [1, 2])) == [1, 2]
    assert list(drop(5, [1, 2])) == []
    assert list(drop(3, [])) == []
    with pytest.raises(ValueError):
        drop(-1, [1])


def test_sliding_window_basic() -> None:
    assert list(sliding_window([1, 2, 3, 4], 3)) == [(1, 2, 3), (2, 3, 4)]
    assert list(sliding_window([1, 2, 3], 1)) == [(1,), (2,), (3,)]
    assert list(sliding_window([1, 2, 3], 3)) == [(1, 2, 3)]


def test_sliding_window_edge_cases() -> None:
    assert list(sliding_window([], 2)) == []
    assert list(sliding_window([1, 2], 3)) == []  # k > довжини
    with pytest.raises(ValueError):
        sliding_window([1, 2, 3], 0)  # помилка одразу, без ітерації
    with pytest.raises(ValueError):
        sliding_window([1, 2, 3], -2)


def test_sliding_window_on_infinite_stream() -> None:
    assert take(3, sliding_window(count(1), 2)) == [(1, 2), (2, 3), (3, 4)]
