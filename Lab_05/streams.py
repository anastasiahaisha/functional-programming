"""Лабораторна №5 (варіант 2): ліниві потоки простих чисел.

Усе обчислюється лише на запит. Нескінченні потоки обмежуються take/islice/takewhile.
"""

from collections import deque
from collections.abc import Iterable, Iterator
from itertools import accumulate, count, islice, starmap, takewhile
from typing import TypeVar

T = TypeVar("T")


# --- базові утиліти ---
def naturals(start: int = 1) -> Iterator[int]:
    """Нескінченний потік натуральних чисел (yield from count)."""
    yield from count(start)


def take(n: int, it: Iterable[T]) -> list[T]:
    """Перші n елементів (матеріалізація лише фінального результату)."""
    if n < 0:
        raise ValueError(f"n must be >= 0, got {n}")
    return list(islice(it, n))


def drop(n: int, it: Iterable[T]) -> Iterator[T]:
    """Пропустити перші n елементів і повернути ітератор із решти."""
    if n < 0:
        raise ValueError(f"n must be >= 0, got {n}")
    iterator = iter(it)
    next(islice(iterator, n, n), None)  # «промотати» n елементів
    return iterator


def sliding_window(it: Iterable[T], k: int) -> Iterator[tuple[T, ...]]:
    """Ковзні вікна розміру k без матеріалізації джерела (deque(maxlen=k)).

    k <= 0 -> ValueError одразу (до початку ітерації); k > довжини -> порожньо.
    """
    if k <= 0:
        raise ValueError(f"window size must be > 0, got {k}")
    return _windows(iter(it), k)


def _windows(iterator: Iterator[T], k: int) -> Iterator[tuple[T, ...]]:
    window: deque[T] = deque(maxlen=k)
    for _ in range(k):
        try:
            window.append(next(iterator))
        except StopIteration:
            return  # елементів менше за k — жодного вікна
    yield tuple(window)
    for x in iterator:
        window.append(x)  # найстаріший елемент виштовхується автоматично
        yield tuple(window)


# --- прості числа ---
def primes() -> Iterator[int]:
    """Нескінченний потік простих: інкрементальне решето Ератосфена.

    Не створює наперед великого списку: словник `composites` зберігає лише
    «найближче складене число -> прості, що його породили».
    """
    composites: dict[int, list[int]] = {}
    for n in count(2):
        factors = composites.pop(n, None)
        if factors is None:  # n не викреслене -> просте
            composites[n * n] = [n]
            yield n
        else:  # n складене: переносимо кожен простий множник на наступне кратне
            for p in factors:
                composites.setdefault(n + p, []).append(p)


def _no_divisors(n: int, found: list[int]) -> bool:
    """True, якщо n не ділиться на жоден знайдений простий p із p*p <= n."""
    return all(n % p for p in takewhile(lambda p: p * p <= n, found))


def primes_trial_division(candidates: Iterable[int] | None = None) -> Iterator[int]:
    """Прості перебором дільників: n просте, якщо не ділиться на знайдені прості p, p*p <= n.

    `candidates` — ліниве джерело кандидатів (за замовчуванням count(2)).
    """
    found: list[int] = []
    for n in count(2) if candidates is None else candidates:
        if n >= 2 and _no_divisors(n, found):
            found.append(n)
            yield n


def first_n_primes(n: int) -> list[int]:
    return take(n, primes())


def nth_prime(n: int) -> int:
    """n-те просте (нумерація з 1) без створення списку."""
    if n < 1:
        raise ValueError(f"n must be >= 1, got {n}")
    return next(islice(primes(), n - 1, None))


def primes_below(limit: int) -> Iterator[int]:
    """Ліниві прості менші за limit (потік зупиняється через takewhile)."""
    return takewhile(lambda p: p < limit, primes())


def prime_windows(k: int = 2) -> Iterator[tuple[int, ...]]:
    """Вікна k сусідніх простих: (2,3), (3,5), (5,7), ... при k=2."""
    return sliding_window(primes(), k)


def prime_gaps() -> Iterator[int]:
    """Різниці сусідніх простих: 1, 2, 2, 4, 2, 4, ..."""
    return starmap(lambda a, b: b - a, sliding_window(primes(), 2))


def twin_primes() -> Iterator[tuple[int, ...]]:
    """Прості-близнюки: (3,5), (5,7), (11,13), ..."""
    return (w for w in sliding_window(primes(), 2) if w[1] - w[0] == 2)


def prime_prefix_sums() -> Iterator[int]:
    """Префіксні суми простих: 2, 5, 10, 17, 28, ..."""
    return accumulate(primes())
