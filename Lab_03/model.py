"""Незмінна модель бібліотечного каталогу (варіант 2).

Author, Book, Catalog — @dataclass(frozen=True, slots=True).
Жанри — frozenset, колекція книг — tuple, метадані — MappingProxyType.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType


def freeze_meta(source: Mapping[str, str]) -> Mapping[str, str]:
    """Read-only view над КОПІЄЮ словника (зовнішні зміни джерела не видно)."""
    return MappingProxyType(dict(source))


def make_meta(**kwargs: str) -> Mapping[str, str]:
    return freeze_meta(kwargs)


@dataclass(frozen=True, slots=True)
class Author:
    id: int
    name: str
    country: str


@dataclass(frozen=True, slots=True)
class Book:
    isbn: str
    title: str
    author: Author
    genres: frozenset[str]
    available: bool = True
    edition: int = 1
    # MappingProxyType не хешується, тому поле виключено з hash (але бере участь у ==).
    metadata: Mapping[str, str] = field(default_factory=make_meta, hash=False)


@dataclass(frozen=True, slots=True)
class Catalog:
    books: tuple[Book, ...] = ()
