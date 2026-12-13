"""Чисте ядро: конвеєр очищення, фільтрації й ранжування каталогу товарів.

pipeline — через reduce; mapf/filt і налаштовувані кроки — через partial;
вибір полів і методів — через operator (itemgetter, attrgetter, methodcaller).
"""

from collections.abc import Callable, Iterable
from functools import partial, reduce
from operator import attrgetter, itemgetter, methodcaller
from typing import Any

from loaders import load_products
from models import Product

Row = dict[str, Any]

# --- «гетери» та методи замість lambda ---
get_name = itemgetter("name")
get_category = itemgetter("category")
get_price = itemgetter("price")
get_rating = itemgetter("rating")
get_stock = itemgetter("stock")
get_final_price = itemgetter("final_price")

strip = methodcaller("strip")
lower = methodcaller("lower")
title = methodcaller("title")


def _apply(acc: Any, func: Callable[[Any], Any]) -> Any:
    return func(acc)


def pipeline(value: Any, *funcs: Callable[[Any], Any]) -> Any:
    """Пропускає значення через функції по черзі (згортка reduce)."""
    return reduce(_apply, funcs, value)


def mapf(fn: Callable[[Any], Any]) -> Callable[[Iterable[Any]], Any]:
    return partial(map, fn)


def filt(pred: Callable[[Any], bool]) -> Callable[[Iterable[Any]], Any]:
    return partial(filter, pred)


# --- чисті кроки конвеєра ---
def collapse_spaces(text: str) -> str:
    return " ".join(text.split())


def normalize(r: Row) -> Row:
    """Очищає назву/категорію й приводить типи (повертає новий словник)."""
    return {
        "name": title(collapse_spaces(get_name(r))),
        "category": lower(strip(get_category(r))),
        "price": float(get_price(r)),
        "rating": float(get_rating(r)),
        "stock": int(get_stock(r)),
    }


def in_stock(min_stock: int, r: Row) -> bool:
    return bool(get_stock(r) >= min_stock)


def with_final_price(coef: float, r: Row) -> Row:
    """Додає final_price = price * coef (вхідний запис не змінюється)."""
    return {**r, "final_price": round(get_price(r) * coef, 2)}


def take(n: int, items: Iterable[Row]) -> list[Row]:
    return list(items)[:n]


def top_n(n: int) -> Callable[[Iterable[Row]], list[Row]]:
    if n < 0:
        raise ValueError(f"top must be >= 0, got {n}")
    return partial(take, n)


def rank(rows: Iterable[Row]) -> list[Row]:
    """rating ↓, final_price ↑, name ↑ — стабільне сортування у три проходи."""
    result: list[Row] = pipeline(
        rows,
        partial(sorted, key=get_name),
        partial(sorted, key=get_final_price),
        partial(sorted, key=get_rating, reverse=True),
    )
    return result


def clean_and_rank(src: Any, top: int = 3, coef: float = 1.0, min_stock: int = 1) -> list[Row]:
    """Завантаження -> очищення -> наявні -> ціна з коефіцієнтом -> рейтинг -> Top-N."""
    result: list[Row] = pipeline(
        src,
        load_products,
        mapf(normalize),
        filt(partial(in_stock, min_stock)),
        mapf(partial(with_final_price, coef)),
        list,
        rank,
        top_n(top),
    )
    return result


# --- агрегація через reduce ---
def _add_value(acc: dict[str, float], r: Row) -> dict[str, float]:
    c = get_category(r)
    return {**acc, c: acc.get(c, 0.0) + get_price(r) * get_stock(r)}


def category_stock_value(rows: Iterable[Row]) -> dict[str, float]:
    """Вартість запасу по категоріях; для порожніх даних — {} завдяки початковому значенню."""
    return reduce(_add_value, rows, {})


# --- operator.attrgetter для об'єктів Product ---
def sort_products(products: Iterable[Product], *attrs: str, reverse: bool = False) -> list[Product]:
    """Сортування об'єктів за атрибутами: sort_products(items, 'category', 'price')."""
    return sorted(products, key=attrgetter(*attrs), reverse=reverse)
