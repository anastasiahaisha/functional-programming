import inspect
from collections.abc import Callable

import pytest

from decorators import timed


def make_clock(*ticks: float) -> Callable[[], float]:
    it = iter(ticks)
    return lambda: next(it)


def test_timed_uses_clock_and_logger() -> None:
    logs: list[str] = []

    @timed("work", unit="ms", logger=logs.append, clock=make_clock(0.0, 0.012345))
    def work(x: int) -> int:
        return x * x

    assert work(5) == 25
    assert logs == ["[timed] work took 12.345 ms"]


def test_timed_units() -> None:
    for unit, expected in (("s", "2.000 s"), ("ms", "2000.000 ms"), ("us", "2000000.000 us")):
        logs: list[str] = []

        @timed(unit=unit, logger=logs.append, clock=make_clock(1.0, 3.0))  # type: ignore[arg-type]
        def f() -> None:
            return None

        f()
        assert logs == [f"[timed] f took {expected}"]


def test_timed_default_label_is_function_name() -> None:
    logs: list[str] = []

    @timed(logger=logs.append, clock=make_clock(0.0, 0.001))
    def compute() -> int:
        return 1

    compute()
    assert "compute" in logs[0]


def test_timed_logs_even_on_exception() -> None:
    logs: list[str] = []

    @timed("boom", logger=logs.append, clock=make_clock(0.0, 0.5))
    def boom() -> None:
        raise ValueError("bad")

    with pytest.raises(ValueError, match="bad"):
        boom()
    assert logs == ["[timed] boom took 500.000 ms"]


def test_timed_passes_args_and_kwargs() -> None:
    @timed(clock=make_clock(0.0, 0.0))
    def add(a: int, b: int = 0) -> int:
        return a + b

    assert add(1, b=2) == 3


def test_timed_invalid_unit() -> None:
    with pytest.raises(ValueError):
        timed(unit="min")  # type: ignore[arg-type]


def test_timed_preserves_metadata() -> None:
    @timed(clock=make_clock(0.0, 0.0))
    def documented(x: int) -> int:
        """Doc of documented."""
        return x

    assert documented.__name__ == "documented"
    assert documented.__doc__ == "Doc of documented."
    assert hasattr(documented, "__wrapped__")
    assert inspect.unwrap(documented)(4) == 4
