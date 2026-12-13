"""Поліморфне завантаження товарів через @singledispatch (JSON і CSV)."""

import csv
import io
import json
from functools import singledispatch
from pathlib import Path
from typing import Any

Records = list[dict[str, Any]]


def _ensure_records(data: Any) -> Records:
    """Перевіряє, що дані — список словників."""
    if not isinstance(data, (list, tuple)) or not all(isinstance(x, dict) for x in data):
        raise ValueError("Expected list of dicts")
    return list(data)


def _parse_text(text: str) -> Records:
    """JSON, якщо текст починається з '[', інакше CSV із заголовком."""
    s = text.strip()
    if s.startswith("["):
        return _ensure_records(json.loads(s))
    return list(csv.DictReader(io.StringIO(s)))


@singledispatch
def load_products(src: Any) -> Records:
    """Єдина точка входу: JSON-рядок, CSV-текст, шлях (str/Path), файл, list/tuple."""
    raise TypeError(f"Unsupported type: {type(src)!r}")


@load_products.register
def _(src: str) -> Records:
    s = src.strip()
    if s.startswith("[") or "\n" in src:  # JSON-рядок або CSV-текст (багаторядковий)
        return _parse_text(s)
    return _parse_text(Path(src).read_text(encoding="utf-8"))  # шлях до .json/.csv


@load_products.register
def _(src: Path) -> Records:
    return _parse_text(src.read_text(encoding="utf-8"))


@load_products.register
def _(src: io.TextIOBase) -> Records:
    return _parse_text(src.read())  # відкритий файл або StringIO


@load_products.register
def _(src: list) -> Records:  # type: ignore[type-arg]
    return _ensure_records(src)


@load_products.register
def _(src: tuple) -> Records:  # type: ignore[type-arg]
    return _ensure_records(src)
