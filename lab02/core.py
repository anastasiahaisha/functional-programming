"""Чисте ядро лабораторної №2 (варіант 2 — Успішність студентів).

Конвеєр: filter (достатньо оцінок) -> map (середній бал) -> map (бонус групі)
-> sorted (бал спадно, id зростання) -> Top-N. Агрегація — через reduce.
Жодних мутацій вхідних даних, I/O чи глобального стану.
"""

from collections.abc import Callable, Iterable, Iterator
from functools import reduce
from itertools import islice
from typing import Any, TypedDict


class Student(TypedDict):
    id: int
    name: str
    group: str
    scores: list[float]


class ScoredStudent(Student):
    avg: float


class Stats(TypedDict):
    count: int
    sum_avg: float
    group_avg: dict[str, float]


Transform = Callable[[Iterable[ScoredStudent]], Iterable[ScoredStudent]]


# --- Комбінатори ---
def compose(*funcs: Callable[[Any], Any]) -> Callable[[Any], Any]:
    """compose(f, g, h)(x) == f(g(h(x))) — виконується справа наліво."""

    def inner(x: Any) -> Any:
        return reduce(lambda acc, f: f(acc), reversed(funcs), x)

    return inner


def pipe(x: Any, *funcs: Callable[[Any], Any]) -> Any:
    """pipe(x, f, g, h) == h(g(f(x))) — зліва направо."""
    return reduce(lambda acc, f: f(acc), funcs, x)


# --- Чисті допоміжні функції ---
def average(scores: Iterable[float]) -> float:
    values = list(scores)
    return sum(values) / len(values) if values else 0.0


# --- Чисті трансформації (кожна повертає нові об'єкти) ---
def enough_scores(min_scores: int) -> Callable[[Iterable[Student]], Iterator[Student]]:
    """filter: лишає студентів, у яких не менше min_scores оцінок."""
    return lambda students: filter(lambda s: len(s["scores"]) >= min_scores, students)


def with_avg() -> Callable[[Iterable[Student]], Iterator[ScoredStudent]]:
    """map: додає поле avg (новий словник)."""
    return lambda students: ({**s, "avg": average(s["scores"])} for s in students)


def boost_group(
    group: str, bonus: float
) -> Callable[[Iterable[ScoredStudent]], Iterator[ScoredStudent]]:
    """map: додає бонус до середнього балу студентів обраної групи."""

    def boosted(s: ScoredStudent) -> ScoredStudent:
        return {**s, "avg": s["avg"] + bonus} if s["group"] == group else {**s}

    return lambda students: map(boosted, students)


def sort_by_avg_desc() -> Callable[[Iterable[ScoredStudent]], list[ScoredStudent]]:
    """Сортування за двома ключами: avg спадно, id зростання."""
    return lambda students: sorted(students, key=lambda s: (-s["avg"], s["id"]))


def take(n: int | None) -> Callable[[Iterable[ScoredStudent]], list[ScoredStudent]]:
    """Top-N через islice (n=None — без обмеження)."""
    return lambda students: list(islice(students, n))


# --- reduce-агрегація ---
_Acc = tuple[int, float, dict[str, tuple[int, float]]]


def _step(acc: _Acc, student: ScoredStudent) -> _Acc:
    count, total, groups = acc
    g_count, g_sum = groups.get(student["group"], (0, 0.0))
    new_groups = {**groups, student["group"]: (g_count + 1, g_sum + student["avg"])}
    return count + 1, total + student["avg"], new_groups


def reduce_stats(students: Iterable[ScoredStudent]) -> Stats:
    """count, sum_avg та group_avg (середній бал по кожній групі)."""
    init: _Acc = (0, 0.0, {})
    count, total, groups = reduce(_step, students, init)
    return {
        "count": count,
        "sum_avg": total,
        "group_avg": {g: s / c for g, (c, s) in groups.items()},
    }


# --- складання конвеєра ---
def build_pipeline(
    *,
    min_scores: int,
    boost_group_name: str,
    bonus: float,
    top_n: int | None,
) -> Callable[[Iterable[Student]], list[ScoredStudent]]:
    """Повертає налаштований конвеєр (функція вищого порядку)."""
    return compose(
        take(top_n),
        sort_by_avg_desc(),
        boost_group(boost_group_name, bonus),
        with_avg(),
        enough_scores(min_scores),
        normalize_names(),
    )


def normalize_names() -> Callable[[Iterable[Student]], Iterator[Student]]:
    """map: нормалізація імені до розрахунків (на вхідному типі Student)."""
    return lambda students: ({**s, "name": s["name"].strip().title()} for s in students)
