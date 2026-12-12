import inspect
from collections.abc import Callable
from typing import Any

import pytest

from decorators import retries


def flaky(fail_times: int, exc: BaseException) -> tuple[Callable[[], str], list[int]]:
    calls: list[int] = []

    def fn() -> str:
        calls.append(1)
        if len(calls) <= fail_times:
            raise exc
        return "ok"

    return fn, calls


def test_success_on_third_attempt_without_real_sleep() -> None:
    sleeps: list[float] = []
    fn, calls = flaky(2, RuntimeError("boom"))
    wrapped = retries(attempts=3, sleep=sleeps.append)(fn)
    assert wrapped() == "ok"
    assert len(calls) == 3
    assert sleeps == [0.0, 0.0]


def test_exponential_backoff_delays() -> None:
    sleeps: list[float] = []
    fn, _ = flaky(3, TimeoutError())
    wrapped = retries(attempts=4, delay=1.0, backoff=2.0, sleep=sleeps.append)(fn)
    assert wrapped() == "ok"
    assert sleeps == [1.0, 2.0, 4.0]


def test_fixed_delay_with_backoff_one() -> None:
    sleeps: list[float] = []
    fn, _ = flaky(2, TimeoutError())
    retries(attempts=3, delay=0.5, backoff=1.0, sleep=sleeps.append)(fn)()
    assert sleeps == [0.5, 0.5]


def test_jitter_is_deterministic_with_injected_rand() -> None:
    sleeps: list[float] = []
    fn, _ = flaky(2, TimeoutError())
    wrapped = retries(
        attempts=3, delay=1.0, backoff=2.0, jitter=0.2, sleep=sleeps.append, rand=lambda: 0.5
    )(fn)
    wrapped()
    assert sleeps == pytest.approx([1.1, 2.1])  # 1*2^0 + 0.5*0.2 ; 1*2^1 + 0.5*0.2


def test_all_attempts_fail_raises_last_exception() -> None:
    sleeps: list[float] = []
    fn, calls = flaky(10, ConnectionError("down"))
    wrapped = retries(attempts=3, exceptions=(ConnectionError,), sleep=sleeps.append)(fn)
    with pytest.raises(ConnectionError, match="down"):
        wrapped()
    assert len(calls) == 3
    assert len(sleeps) == 2  # після останньої спроби не спимо


def test_attempts_one_means_no_retry() -> None:
    fn, calls = flaky(5, TimeoutError())
    with pytest.raises(TimeoutError):
        retries(attempts=1, sleep=lambda _: None)(fn)()
    assert len(calls) == 1


def test_unlisted_exception_is_not_retried() -> None:
    fn, calls = flaky(5, KeyError("x"))
    wrapped = retries(attempts=3, exceptions=(TimeoutError,), sleep=lambda _: None)(fn)
    with pytest.raises(KeyError):
        wrapped()
    assert len(calls) == 1


def test_tuple_of_exception_types() -> None:
    sleeps: list[float] = []
    outcomes: list[BaseException] = [TimeoutError(), ConnectionError()]

    def fn() -> str:
        if outcomes:
            raise outcomes.pop(0)
        return "done"

    wrapped = retries(attempts=3, exceptions=(TimeoutError, ConnectionError), sleep=sleeps.append)
    assert wrapped(fn)() == "done"
    assert len(sleeps) == 2


def test_logger_messages() -> None:
    logs: list[str] = []
    fn, _ = flaky(10, TimeoutError("t"))
    wrapped = retries(attempts=2, sleep=lambda _: None, logger=logs.append)(fn)
    with pytest.raises(TimeoutError):
        wrapped()
    assert "attempt 1 failed" in logs[0]
    assert "fail after 2 attempts" in logs[1]


def test_args_and_kwargs_are_forwarded() -> None:
    @retries(attempts=2, sleep=lambda _: None)
    def add(a: int, b: int = 0) -> int:
        return a + b

    assert add(2, b=3) == 5


@pytest.mark.parametrize(
    "kwargs",
    [{"attempts": 0}, {"delay": -1.0}, {"jitter": -0.1}, {"backoff": 0.5}],
)
def test_invalid_parameters(kwargs: dict[str, Any]) -> None:
    with pytest.raises(ValueError):
        retries(**kwargs)


def test_retries_preserves_metadata() -> None:
    @retries(attempts=2, sleep=lambda _: None)
    def documented(x: int) -> int:
        """Doc of documented."""
        return x

    assert documented.__name__ == "documented"
    assert documented.__doc__ == "Doc of documented."
    assert inspect.unwrap(documented).__name__ == "documented"
