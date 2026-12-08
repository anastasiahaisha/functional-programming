"""Порівняння часу: мутабельна база vs immutable-модель.

Запуск: pytest -q --durations=5 -s
"""

import time
from typing import Any

from core import add_genre, set_available
from legacy_mutable import add_genre_in_place, set_available_in_place
from model import Author, Book

N = 20_000


def test_mutable_vs_immutable_timing() -> None:
    author = Author(1, "Ada", "UK")

    mutable: list[dict[str, Any]] = [
        {"isbn": str(i), "genres": {"g"}, "available": True} for i in range(N)
    ]
    t0 = time.perf_counter()
    for book in mutable:
        add_genre_in_place(book, "new")
        set_available_in_place(book, False)
    t_mut = time.perf_counter() - t0

    immutable = tuple(Book(str(i), "t", author, frozenset({"g"})) for i in range(N))
    t0 = time.perf_counter()
    updated = tuple(set_available(add_genre(b, "new"), False) for b in immutable)
    t_imm = time.perf_counter() - t0

    print(f"\nmutable: {t_mut:.4f}s | immutable: {t_imm:.4f}s | x{t_imm / t_mut:.1f}")
    assert all(b.genres == {"g", "new"} and not b.available for b in updated)
    assert all(b.genres == {"g"} and b.available for b in immutable)  # оригінал цілий
    assert all(b["genres"] == {"g", "new"} for b in mutable)
