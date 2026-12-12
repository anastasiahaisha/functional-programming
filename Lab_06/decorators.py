"""Параметризовані декоратори (фабрики декораторів) для лабораторної №6.

Усі зовнішні залежності (clock, sleep, rand, logger) передаються як Callable,
тому тести детерміновані й не чекають реального часу.
"""

import functools
import random
import time
from collections.abc import Callable
from typing import Literal, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")

Unit = Literal["s", "ms", "us"]
_FACTORS: dict[str, float] = {"s": 1.0, "ms": 1e3, "us": 1e6}


def no_log(_: str) -> None:
    """Логер за замовчуванням: нічого не робить."""


def timed(
    label: str | None = None,
    *,
    unit: Unit = "ms",
    logger: Callable[[str], None] = no_log,
    clock: Callable[[], float] = time.perf_counter,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Логує час виконання функції (навіть якщо вона кинула виняток)."""
    if unit not in _FACTORS:
        raise ValueError(f"unit must be one of {sorted(_FACTORS)}, got {unit!r}")
    factor = _FACTORS[unit]

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        name = label or func.__name__

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            start = clock()
            try:
                return func(*args, **kwargs)
            finally:
                elapsed = (clock() - start) * factor
                logger(f"[timed] {name} took {elapsed:.3f} {unit}")

        return wrapper

    return decorator


def retries(
    attempts: int = 3,
    exceptions: tuple[type[BaseException], ...] = (Exception,),
    delay: float = 0.0,
    backoff: float = 1.0,
    jitter: float = 0.0,
    *,
    sleep: Callable[[float], None] = time.sleep,
    rand: Callable[[], float] = random.random,
    logger: Callable[[str], None] = no_log,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Повторює виклик при вказаних винятках.

    Затримка перед спробою i+1: delay * backoff**(i-1) + rand() * jitter.
    backoff=1.0 — фіксована затримка, >1.0 — експоненційна.
    Після останньої невдалої спроби кидається останній виняток.
    """
    if attempts < 1:
        raise ValueError(f"attempts must be >= 1, got {attempts}")
    if delay < 0 or jitter < 0:
        raise ValueError("delay and jitter must be >= 0")
    if backoff < 1.0:
        raise ValueError(f"backoff must be >= 1.0, got {backoff}")

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            attempt = 1
            while True:
                try:
                    return func(*args, **kwargs)
                except exceptions as exc:
                    if attempt == attempts:
                        logger(f"[retries] fail after {attempt} attempts: {exc!r}")
                        raise
                    extra = rand() * jitter if jitter else 0.0
                    wait = delay * backoff ** (attempt - 1) + extra
                    logger(f"[retries] attempt {attempt} failed: {exc!r}; sleeping {wait:.3f}s")
                    sleep(wait)
                    attempt += 1

        return wrapper

    return decorator


def reliable(
    *,
    attempts: int = 3,
    exceptions: tuple[type[BaseException], ...] = (TimeoutError, ConnectionError),
    delay: float = 0.0,
    backoff: float = 2.0,
    jitter: float = 0.0,
    label: str | None = None,
    unit: Unit = "ms",
    sleep: Callable[[float], None] = time.sleep,
    rand: Callable[[], float] = random.random,
    logger: Callable[[str], None] = no_log,
    clock: Callable[[], float] = time.perf_counter,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Композиція декораторів: @timed(...) поверх @retries(...).

    Таймер зовнішній, тому вимірює загальний час разом з усіма повторами.
    """
    retry_deco = retries(
        attempts, exceptions, delay, backoff, jitter, sleep=sleep, rand=rand, logger=logger
    )
    timing_deco = timed(label, unit=unit, logger=logger, clock=clock)

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        return timing_deco(retry_deco(func))

    return decorator
