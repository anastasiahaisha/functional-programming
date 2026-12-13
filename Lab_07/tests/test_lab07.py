import io
from copy import deepcopy
from functools import partial, reduce
from operator import attrgetter, itemgetter, methodcaller, mul
from pathlib import Path
from typing import Any

import pytest

from core import (
    Row,
    category_stock_value,
    clean_and_rank,
    in_stock,
    normalize,
    pipeline,
    rank,
    sort_products,
    top_n,
    with_final_price,
)
from loaders import load_products
from models import Product

RAW: list[dict[str, Any]] = [
    {
        "name": "  usb-c cable ",
        "category": " Accessories ",
        "price": "199.0",
        "rating": "4.5",
        "stock": "25",
    },
    {
        "name": "wireless   MOUSE",
        "category": "Accessories",
        "price": 549.5,
        "rating": 4.7,
        "stock": 10,
    },
    {
        "name": "mechanical keyboard",
        "category": "Accessories",
        "price": 1899,
        "rating": 4.7,
        "stock": 3,
    },
    {"name": "gaming laptop", "category": "Computers", "price": 45999, "rating": 4.9, "stock": 2},
    {"name": "old monitor", "category": "Displays", "price": 3200, "rating": 4.1, "stock": 0},
    {"name": "4k monitor", "category": "Displays", "price": 12999, "rating": 4.6, "stock": 5},
    {"name": "hdmi cable", "category": "Accessories", "price": 149, "rating": 4.5, "stock": 40},
]
JSON_STR = (
    '[{"name": " a ", "category": "X", "price": 10, "rating": 4.0, "stock": 1},'
    ' {"name": "b", "category": "Y", "price": 20, "rating": 5.0, "stock": 2}]'
)
CSV_TEXT = "name,category,price,rating,stock\n a ,X,10,4.0,1\nb,Y,20,5.0,2\n"


def names(rows: list[Row]) -> list[str]:
    return [r["name"] for r in rows]


# ---------- pipeline / reduce ----------
def inc(x: int) -> int:
    return x + 1


def dbl(x: int) -> int:
    return x * 2


def test_pipeline_order() -> None:
    assert pipeline(3, inc, dbl, inc) == 9  # ((3+1)*2)+1


def test_pipeline_no_funcs() -> None:
    assert pipeline(5) == 5


def test_reduce_initial_value() -> None:
    assert reduce(mul, [], 1) == 1


# ---------- partial ----------
def test_partial_with_final_price() -> None:
    discount = partial(with_final_price, 0.9)
    r = {"price": 100.0}
    assert discount(r)["final_price"] == 90.0
    assert "final_price" not in r  # вхідний запис не змінено


def test_partial_in_stock() -> None:
    at_least_five = partial(in_stock, 5)
    assert at_least_five({"stock": 5})
    assert not at_least_five({"stock": 4})


# ---------- operator ----------
def test_itemgetter_multiple_keys() -> None:
    rows = [{"a": 1, "b": 2}, {"a": 1, "b": 1}, {"a": 0, "b": 9}]
    assert sorted(rows, key=itemgetter("a", "b")) == [
        {"a": 0, "b": 9},
        {"a": 1, "b": 1},
        {"a": 1, "b": 2},
    ]


def test_methodcaller() -> None:
    assert methodcaller("strip")("  x ") == "x"
    assert methodcaller("title")("hello world") == "Hello World"


def test_attrgetter_sort_products() -> None:
    items = [Product("B", "x", 5.0, 4.0, 1), Product("A", "x", 9.0, 4.0, 1)]
    assert [p.name for p in sort_products(items, "price")] == ["B", "A"]
    assert [p.name for p in sort_products(items, "name")] == ["A", "B"]
    assert attrgetter("rating", "price")(items[0]) == (4.0, 5.0)


def test_normalize() -> None:
    assert normalize(RAW[0]) == {
        "name": "Usb-C Cable",
        "category": "accessories",
        "price": 199.0,
        "rating": 4.5,
        "stock": 25,
    }
    assert normalize(RAW[1])["name"] == "Wireless Mouse"  # зайві пробіли всередині


# ---------- singledispatch ----------
def test_load_json_str() -> None:
    assert len(load_products(JSON_STR)) == 2


def test_load_csv_text() -> None:
    rows = load_products(CSV_TEXT)
    assert len(rows) == 2 and rows[1]["name"] == "b"


def test_load_str_path_json_and_csv(tmp_path: Path) -> None:
    j, c = tmp_path / "a.json", tmp_path / "a.csv"
    j.write_text(JSON_STR, encoding="utf-8")
    c.write_text(CSV_TEXT, encoding="utf-8")
    assert load_products(str(j)) == load_products(JSON_STR)
    assert load_products(str(c)) == load_products(CSV_TEXT)


def test_load_path_json_and_csv(tmp_path: Path) -> None:
    j, c = tmp_path / "a.json", tmp_path / "a.csv"
    j.write_text(JSON_STR, encoding="utf-8")
    c.write_text(CSV_TEXT, encoding="utf-8")
    assert load_products(j) == load_products(JSON_STR)
    assert load_products(c) == load_products(CSV_TEXT)


def test_load_open_files(tmp_path: Path) -> None:
    j, c = tmp_path / "a.json", tmp_path / "a.csv"
    j.write_text(JSON_STR, encoding="utf-8")
    c.write_text(CSV_TEXT, encoding="utf-8")
    with open(j, encoding="utf-8") as f:
        assert load_products(f) == load_products(JSON_STR)
    with open(c, encoding="utf-8", newline="") as f:
        assert load_products(f) == load_products(CSV_TEXT)


def test_stringio_dispatches_as_textio() -> None:
    assert isinstance(io.StringIO(JSON_STR), io.TextIOBase)
    assert load_products(io.StringIO(JSON_STR)) == load_products(JSON_STR)
    assert load_products(io.StringIO(CSV_TEXT)) == load_products(CSV_TEXT)


def test_load_list_and_tuple() -> None:
    assert load_products(RAW) == RAW
    assert load_products(tuple(RAW)) == RAW


def test_load_bad_list_and_type() -> None:
    with pytest.raises(ValueError):
        load_products([1, 2, 3])
    with pytest.raises(ValueError):
        load_products([{"a": 1}, 5])  # перевіряється кожен елемент
    with pytest.raises(TypeError):
        load_products(123)


def test_load_empty_sources() -> None:
    assert load_products([]) == []
    assert load_products("name,category,price,rating,stock\n") == []


def test_all_sources_give_same_ranking(tmp_path: Path) -> None:
    j, c = tmp_path / "a.json", tmp_path / "a.csv"
    j.write_text(JSON_STR, encoding="utf-8")
    c.write_text(CSV_TEXT, encoding="utf-8")
    results = [
        clean_and_rank(src, top=5)
        for src in (JSON_STR, CSV_TEXT, str(j), j, str(c), c, load_products(JSON_STR))
    ]
    assert all(r == results[0] for r in results)


# ---------- clean_and_rank ----------
def test_clean_and_rank_top3_and_filter() -> None:
    result = clean_and_rank(RAW, top=3)
    assert names(result) == ["Gaming Laptop", "Wireless Mouse", "Mechanical Keyboard"]


def test_out_of_stock_is_excluded() -> None:
    assert "Old Monitor" not in names(clean_and_rank(RAW, top=100))
    assert len(clean_and_rank(RAW, top=100)) == 6


def test_tie_breaks_by_price_then_name() -> None:
    ranked = names(clean_and_rank(RAW, top=100))
    assert ranked.index("Wireless Mouse") < ranked.index("Mechanical Keyboard")  # 4.7: дешевший
    assert ranked.index("Hdmi Cable") < ranked.index("Usb-C Cable")  # 4.5: дешевший


def test_tie_breaks_by_name_when_price_equal() -> None:
    rows = [
        {"name": "b", "category": "x", "price": 10, "rating": 4, "stock": 1},
        {"name": "a", "category": "x", "price": 10, "rating": 4, "stock": 1},
    ]
    assert names(clean_and_rank(rows, top=2)) == ["A", "B"]


def test_coefficient_applies_to_final_price() -> None:
    result = clean_and_rank(RAW, top=1, coef=0.9)
    assert result[0]["final_price"] == 41399.1
    assert result[0]["price"] == 45999.0  # оригінальна ціна збережена


def test_min_stock_parameter() -> None:
    # stock >= 5: mouse (10), 4k monitor (5), usb-c (25), hdmi (40)
    assert len(clean_and_rank(RAW, top=100, min_stock=5)) == 4


def test_top_limits_and_zero() -> None:
    assert len(clean_and_rank(RAW, top=1)) == 1
    assert clean_and_rank(RAW, top=0) == []
    with pytest.raises(ValueError):
        top_n(-1)


def test_clean_and_rank_empty() -> None:
    assert clean_and_rank([]) == []


def test_referential_transparency_and_no_mutation() -> None:
    original = deepcopy(RAW)
    r1 = clean_and_rank(RAW, top=4, coef=1.1)
    r2 = clean_and_rank(RAW, top=4, coef=1.1)
    assert r1 == r2
    assert RAW == original


def test_rank_is_stable_multi_key() -> None:
    rows = [
        {"name": "b", "rating": 4.0, "final_price": 5.0},
        {"name": "a", "rating": 4.0, "final_price": 5.0},
        {"name": "c", "rating": 5.0, "final_price": 9.0},
    ]
    assert names(rank(rows)) == ["c", "a", "b"]


# ---------- reduce-агрегація ----------
def test_category_stock_value() -> None:
    rows = [
        {"category": "a", "price": 10.0, "stock": 2},
        {"category": "a", "price": 5.0, "stock": 1},
        {"category": "b", "price": 1.0, "stock": 3},
    ]
    assert category_stock_value(rows) == {"a": 25.0, "b": 3.0}
    assert category_stock_value([]) == {}


# ---------- total_ordering ----------
def make(rating: float, price: float = 100.0, name: str = "A") -> Product:
    return Product(name, "x", price, rating, 1)


def test_lt_gt() -> None:
    assert make(4.0) < make(5.0)
    assert make(5.0) > make(4.0)


def test_le_ge() -> None:
    assert make(4.0) <= make(4.0)
    assert make(4.0) >= make(4.0)
    assert make(4.0) <= make(5.0)
    assert make(5.0) >= make(4.0)


def test_eq_ne() -> None:
    assert make(4.0) == make(4.0)
    assert make(4.0) != make(4.1)


def test_tie_break_price_then_name() -> None:
    assert make(4.0, price=10) < make(4.0, price=20)
    assert make(4.0, 10, "A") < make(4.0, 10, "B")


def test_sorted_and_max() -> None:
    items = [make(3.0), make(5.0), make(4.0)]
    assert [p.rating for p in sorted(items)] == [3.0, 4.0, 5.0]
    assert max(items).rating == 5.0


def test_not_implemented_for_foreign_types() -> None:
    p = make(4.0)
    assert p.__eq__(5) is NotImplemented
    assert p.__lt__(5) is NotImplemented
    assert p != 5
    with pytest.raises(TypeError):
        p < 5  # noqa: B015


def test_hash_consistent_with_eq() -> None:
    assert hash(make(4.0)) == hash(make(4.0))
    assert len({make(4.0), make(4.0), make(5.0)}) == 2


def test_from_dict() -> None:
    p = Product.from_dict(
        {"name": "n", "category": "c", "price": "9.5", "rating": "4", "stock": "2"}
    )
    assert (p.name, p.price, p.rating, p.stock) == ("n", 9.5, 4.0, 2)
