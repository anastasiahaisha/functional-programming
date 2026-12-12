"""Замикання: лічильник, логер, конфігурація endpoint, імітація нестабільного API."""

import random
import time
from collections.abc import Callable, Mapping, Sequence
from typing import Any
from urllib.parse import urlencode

from decorators import Unit, no_log, reliable

UrlBuilder = Callable[..., str]
Outcome = dict[str, Any] | BaseException


def make_counter(start: int = 0, step: int = 1) -> Callable[[], int]:
    """Лічильник викликів: стан зберігається в замиканні (nonlocal)."""
    value = start

    def inc() -> int:
        nonlocal value
        value += step
        return value

    return inc


def make_logger(prefix: str, sink: Callable[[str], None] = no_log) -> Callable[[str], None]:
    """Логер із префіксом; куди писати (print, список, файл) — вирішує sink."""

    def log(message: str) -> None:
        sink(f"[{prefix}] {message}")

    return log


def make_endpoint(base_url: str, *, default_params: Mapping[str, str] | None = None) -> UrlBuilder:
    """Замикання для конфігурації endpoint: base_url та типові параметри запиту."""
    base = base_url.rstrip("/")
    defaults = dict(default_params or {})

    def build(path: str, **params: str | int) -> str:
        query = urlencode({**defaults, **params})
        url = f"{base}/{path.lstrip('/')}"
        return f"{url}?{query}" if query else url

    return build


def make_flaky_api(script: Sequence[Outcome]) -> Callable[[str], dict[str, Any]]:
    """Імітація нестабільного API за сценарієм.

    Кожен виклик бере наступний елемент: виняток — кидається, словник — повертається.
    Позиція в сценарії — змінний стан замикання (nonlocal).
    """
    position = 0

    def call(url: str) -> dict[str, Any]:
        nonlocal position
        if position >= len(script):
            raise RuntimeError("API script exhausted")
        outcome = script[position]
        position += 1
        if isinstance(outcome, BaseException):
            raise outcome
        return {**outcome, "url": url}

    return call


def make_client(
    base_url: str,
    transport: Callable[[str], dict[str, Any]],
    *,
    attempts: int = 3,
    delay: float = 0.0,
    backoff: float = 2.0,
    jitter: float = 0.0,
    unit: Unit = "ms",
    sleep: Callable[[float], None] = time.sleep,
    rand: Callable[[], float] = random.random,
    logger: Callable[[str], None] = no_log,
    clock: Callable[[], float] = time.perf_counter,
) -> Callable[[str], dict[str, Any]]:
    """Клієнт API: endpoint-замикання + @reliable (retries + timed)."""
    build_url = make_endpoint(base_url)

    @reliable(
        attempts=attempts,
        delay=delay,
        backoff=backoff,
        jitter=jitter,
        label="api.get",
        unit=unit,
        sleep=sleep,
        rand=rand,
        logger=logger,
        clock=clock,
    )
    def get(path: str) -> dict[str, Any]:
        """GET-запит до API з повторами та таймінгом."""
        return transport(build_url(path))

    return get
