from dataclasses import FrozenInstanceError
from typing import Any

import pytest

from core import (
    add_book,
    add_genre,
    available_books,
    books_by_author,
    books_by_genre,
    freeze,
    genre_index,
    new_edition,
    remove_genre,
    set_available,
    update_book,
    with_metadata,
)
from model import Author, Book, Catalog, freeze_meta, make_meta


def make_book(isbn: str = "1", genres: frozenset[str] = frozenset({"fiction"})) -> Book:
    return Book(isbn, "Title", Author(1, "Ada", "UK"), genres, metadata=make_meta(publisher="X"))


# --- frozen / read-only ---
def test_frozen_fields_cannot_be_assigned() -> None:
    book = make_book()
    with pytest.raises(FrozenInstanceError):
        book.title = "other"  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        book.author.name = "Bob"  # type: ignore[misc]


def test_mappingproxy_is_read_only() -> None:
    book = make_book()
    with pytest.raises(TypeError):
        book.metadata["publisher"] = "changed"  # type: ignore[index]


def test_meta_is_copy_of_source() -> None:
    source = {"a": "1"}
    meta = freeze_meta(source)
    source["a"] = "changed"
    assert meta["a"] == "1"


# --- pure updates: немутація і нові копії ---
def test_add_genre_pure() -> None:
    book = make_book()
    expected_original = make_book()
    new = add_genre(book, "classic")
    assert new is not book
    assert book == expected_original  # оригінал не змінився
    assert new.genres == frozenset({"fiction", "classic"})


def test_remove_genre_and_availability() -> None:
    book = make_book(genres=frozenset({"a", "b"}))
    assert remove_genre(book, "a").genres == frozenset({"b"})
    assert set_available(book, False).available is False
    assert book.available is True


def test_new_edition() -> None:
    book = set_available(make_book(), False)
    new = new_edition(book, "2024")
    assert new.edition == 2 and new.available is True
    assert new.metadata["year"] == "2024" and new.metadata["publisher"] == "X"
    assert "year" not in book.metadata and book.edition == 1


def test_with_metadata_keeps_old_and_is_read_only() -> None:
    book = make_book()
    new = with_metadata(book, lang="uk")
    assert new.metadata["lang"] == "uk" and "lang" not in book.metadata
    with pytest.raises(TypeError):
        new.metadata["lang"] = "en"  # type: ignore[index]


def test_catalog_updates_pure() -> None:
    c0 = Catalog()
    b = make_book("1")
    c1 = add_book(c0, b)
    c2 = update_book(c1, "1", lambda x: add_genre(x, "new"))
    assert c0.books == () and c1.books == (b,)
    assert "new" in c2.books[0].genres and "new" not in c1.books[0].genres


def test_catalog_errors() -> None:
    c = add_book(Catalog(), make_book("1"))
    with pytest.raises(ValueError):
        add_book(c, make_book("1"))
    with pytest.raises(KeyError):
        update_book(c, "missing", lambda x: x)


def test_identity_vs_equality() -> None:
    assert make_book() == make_book()
    assert make_book() is not make_book()


# --- хешованість ---
def test_hashability() -> None:
    a, b = make_book("1"), make_book("2")
    assert len({a, b, make_book("1")}) == 2  # Book у set
    assert {a.author: "x"}[Author(1, "Ada", "UK")] == "x"  # Author як ключ dict
    catalog = Catalog((a, b))
    assert hash(catalog) == hash(Catalog((a, b)))  # Catalog хешований


# --- запити та кеш ---
def test_queries() -> None:
    a = make_book("1", frozenset({"x"}))
    b = set_available(make_book("2", frozenset({"x", "y"})), False)
    c = Catalog((a, b))
    assert books_by_genre(c, "y") == (b,)
    assert available_books(c) == (a,)
    assert books_by_author(c, 1) == (a, b)
    assert books_by_author(c, 99) == ()


def test_genre_index_cached() -> None:
    genre_index.cache_clear()
    c = Catalog((make_book("1", frozenset({"x"})), make_book("2", frozenset({"x", "y"}))))
    first = genre_index(c)
    second = genre_index(Catalog(c.books))  # рівний, але інший об'єкт
    assert first == {"x": ("1", "2"), "y": ("2",)}
    assert genre_index.cache_info().hits == 1 and first is second


# --- freeze ---
def test_deep_freeze() -> None:
    data: dict[str, Any] = {"tags": {"a"}, "items": [1, {"k": [2]}]}
    frozen = freeze(data)
    assert frozen["tags"] == frozenset({"a"})
    assert frozen["items"][1]["k"] == (2,)
    with pytest.raises(TypeError):
        frozen["new"] = 1
    data["items"].append(3)  # зміна джерела не впливає
    assert len(frozen["items"]) == 2
