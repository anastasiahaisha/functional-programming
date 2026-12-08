"""Мутабельна «стара» версія — лише як база для порівняння продуктивності."""

from typing import Any


def add_genre_in_place(book: dict[str, Any], genre: str) -> None:
    book["genres"].add(genre)


def set_available_in_place(book: dict[str, Any], available: bool) -> None:
    book["available"] = available
