import inspect
from collections.abc import Callable

import pytest

from closures import make_client, make_flaky_api
from decorators import reliable


def make_clock(*ticks: float) -> Callable[[], float]:
    it = iter(ticks)
    return lambda: next(it)


def test_client_recovers_after_failures_deterministically() -> None:
    sleeps: list[float] = []
    logs: list[str] = []
    transport = make_flaky_api([TimeoutError("t"), ConnectionError("c"), {"id": 7}])
    client = make_client(
        "https://api.example.com/v1",
        transport,
        attempts=4,
        delay=0.05,
        backoff=2.0,
        jitter=0.01,
        sleep=sleeps.append,
        rand=lambda: 0.5,
        logger=logs.append,
        clock=make_clock(0.0, 0.25),
    )
    assert client("users/7") == {"id": 7, "url": "https://api.example.com/v1/users/7"}
    assert sleeps == pytest.approx([0.055, 0.105])  # 0.05 + 0.005 ; 0.10 + 0.005
    assert logs[-1] == "[timed] api.get took 250.000 ms"  # таймер охоплює всі повтори


def test_client_gives_up_after_all_attempts() -> None:
    sleeps: list[float] = []
    logs: list[str] = []
    transport = make_flaky_api([ConnectionError("down")] * 3)
    client = make_client(
        "https://h",
        transport,
        attempts=3,
        sleep=sleeps.append,
        logger=logs.append,
        clock=make_clock(0.0, 1.0),
    )
    with pytest.raises(ConnectionError, match="down"):
        client("x")
    assert len(sleeps) == 2
    assert any("fail after 3 attempts" in m for m in logs)
    assert logs[-1].startswith("[timed] api.get took")  # таймінг логується і при помилці


def test_client_does_not_retry_other_exceptions() -> None:
    sleeps: list[float] = []
    transport = make_flaky_api([ValueError("bad payload"), {"id": 1}])
    client = make_client("https://h", transport, sleep=sleeps.append, clock=make_clock(0.0, 0.0))
    with pytest.raises(ValueError):
        client("x")
    assert sleeps == []


def test_reliable_composition_order_and_metadata() -> None:
    sleeps: list[float] = []

    @reliable(attempts=2, delay=1.0, sleep=sleeps.append, clock=make_clock(0.0, 0.0))
    def op() -> str:
        """Doc of op."""
        return "fine"

    assert op() == "fine"
    assert op.__name__ == "op" and op.__doc__ == "Doc of op."
    assert hasattr(op, "__wrapped__")
    assert inspect.unwrap(op).__name__ == "op"  # крізь обидві обгортки до оригіналу


def test_client_function_metadata_is_preserved() -> None:
    client = make_client("https://h", make_flaky_api([{"a": 1}]), clock=make_clock(0.0, 0.0))
    assert client.__name__ == "get"
    assert client.__doc__ is not None and "GET" in client.__doc__
