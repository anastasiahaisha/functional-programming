"""Pure-оновлення та бізнес-функції. Жодних мутацій: завжди повертаємо нові об'єкти."""

from collections.abc import Callable, Mapping
from dataclasses import replace
from functools import lru_cache
from types import MappingProxyType
from typing import Any

from model import Book, Catalog


# --- pure-оновлення однієї книги ---
def add_genre(book: Book, genre: str) -> Book:
    return replace(book, genres=book.genres | frozenset({genre}))


def remove_genre(book: Book, genre: str) -> Book:
    return replace(book, genres=book.genres - frozenset({genre}))


def set_available(book: Book, available: bool) -> Book:
    return replace(book, available=available)


def with_metadata(book: Book, **updates: str) -> Book:
    return replace(book, metadata=MappingProxyType({**book.metadata, **updates}))


def new_edition(book: Book, year: str) -> Book:
    """Нове видання: edition+1, книга знову доступна, у metadata — рік видання."""
    return replace(
        book,
        edition=book.edition + 1,
        available=True,
        metadata=MappingProxyType({**book.metadata, "year": year}),
    )


# --- pure-оновлення каталогу ---
def add_book(catalog: Catalog, book: Book) -> Catalog:
    if any(b.isbn == book.isbn for b in catalog.books):
        raise ValueError(f"Book {book.isbn} already exists")
    return Catalog(books=catalog.books + (book,))


def update_book(catalog: Catalog, isbn: str, fn: Callable[[Book], Book]) -> Catalog:
    """Застосовує fn до книги з даним isbn; повертає НОВИЙ каталог."""
    if not any(b.isbn == isbn for b in catalog.books):
        raise KeyError(isbn)
    return Catalog(books=tuple(fn(b) if b.isbn == isbn else b for b in catalog.books))


# --- запити ---
def available_books(catalog: Catalog) -> tuple[Book, ...]:
    return tuple(b for b in catalog.books if b.available)


def books_by_genre(catalog: Catalog, genre: str) -> tuple[Book, ...]:
    return tuple(b for b in catalog.books if genre in b.genres)


def books_by_author(catalog: Catalog, author_id: int) -> tuple[Book, ...]:
    return tuple(b for b in catalog.books if b.author.id == author_id)


@lru_cache(maxsize=128)
def genre_index(catalog: Catalog) -> Mapping[str, tuple[str, ...]]:
    """genre -> ISBN-и. Кешується, бо Catalog хешований (frozen + tuple + frozenset)."""
    genres = sorted({g for b in catalog.books for g in b.genres})
    return MappingProxyType(
        {g: tuple(b.isbn for b in catalog.books if g in b.genres) for g in genres}
    )


# --- глибоке заморожування (просунуте завдання) ---
def freeze(obj: Any) -> Any:
    """Рекурсивно: dict -> MappingProxyType, set -> frozenset, list -> tuple."""
    if isinstance(obj, Mapping):
        return MappingProxyType({k: freeze(v) for k, v in obj.items()})
    if isinstance(obj, (set, frozenset)):
        return frozenset(freeze(x) for x in obj)
    if isinstance(obj, (list, tuple)):
        return tuple(freeze(x) for x in obj)
    return obj
