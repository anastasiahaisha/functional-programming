"""Лабораторна №4 (варіант 2): факторіал і біноміальні коефіцієнти.

Рекурсивні функції чисті: не мутують вхідні дані й не мають побічних ефектів.
"""

from functools import lru_cache


def _require_non_negative_int(name: str, value: int) -> None:
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{name} must be int, got {type(value).__name__}")
    if value < 0:
        raise ValueError(f"{name} must be >= 0, got {value}")


# --- Факторіал ---
def factorial(n: int) -> int:
    """Рекурсивний факторіал.

    База: n <= 1 -> 1. Крок: n * factorial(n - 1).
    Глибина рекурсії = n, тому для n > ~1000 буде RecursionError.
    """
    _require_non_negative_int("n", n)
    return _factorial(n)


def _factorial(n: int) -> int:
    if n <= 1:  # база рекурсії
        return 1
    return n * _factorial(n - 1)  # крок рекурсії


def factorial_acc(n: int, acc: int = 1) -> int:
    """Псевдо-tail-рекурсія з акумулятором.

    У CPython немає TCO, тому стек росте так само, як і в factorial.
    """
    _require_non_negative_int("n", n)
    if n <= 1:
        return acc
    return factorial_acc(n - 1, acc * n)


def factorial_iter(n: int) -> int:
    """Ітеративний факторіал: без обмеження глибини стека."""
    _require_non_negative_int("n", n)
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


# --- Біноміальні коефіцієнти C(n, k) ---
def binomial_naive(n: int, k: int) -> int:
    """C(n, k) за правилом Паскаля БЕЗ кешу: експоненційна кількість викликів."""
    _require_non_negative_int("n", n)
    _require_non_negative_int("k", k)
    if k > n:
        raise ValueError(f"k must be <= n, got k={k}, n={n}")
    return _binomial_naive(n, k)


def _binomial_naive(n: int, k: int) -> int:
    if k == 0 or k == n:  # база
        return 1
    return _binomial_naive(n - 1, k - 1) + _binomial_naive(n - 1, k)


@lru_cache(maxsize=None, typed=True)  # typed: 3.0 і 3 — різні ключі кешу
def binomial(n: int, k: int) -> int:
    """C(n, k) за правилом Паскаля з мемоізацією (lru_cache).

    База: C(n, 0) = C(n, n) = 1.
    Крок: C(n, k) = C(n-1, k-1) + C(n-1, k).
    Різних станів (n, k) лише O(n*k), тому час O(n*k) замість експоненти.
    Виключення з валідації в кеш не потрапляють.
    """
    _require_non_negative_int("n", n)
    _require_non_negative_int("k", k)
    if k > n:
        raise ValueError(f"k must be <= n, got k={k}, n={n}")
    if k == 0 or k == n:
        return 1
    return binomial(n - 1, k - 1) + binomial(n - 1, k)


def binomial_iter(n: int, k: int) -> int:
    """Ітеративний C(n, k): мультиплікативна формула, O(min(k, n-k)) без стека."""
    _require_non_negative_int("n", n)
    _require_non_negative_int("k", k)
    if k > n:
        raise ValueError(f"k must be <= n, got k={k}, n={n}")
    k = min(k, n - k)
    result = 1
    for i in range(k):
        result = result * (n - i) // (i + 1)
    return result


def binomial_via_factorial(n: int, k: int) -> int:
    """C(n, k) = n! / (k! (n-k)!) — для перехресної перевірки."""
    if not 0 <= k <= n:
        raise ValueError(f"need 0 <= k <= n, got k={k}, n={n}")
    return factorial_iter(n) // (factorial_iter(k) * factorial_iter(n - k))
