"""Демонстрація лабораторної №7 (I/O окремо від ядра)."""

from pathlib import Path

from core import category_stock_value, clean_and_rank, sort_products
from loaders import load_products
from models import Product


def show(title: str, rows: list[dict[str, object]]) -> None:
    print(title)
    for r in rows:
        print(f"  {r['name']}: rating={r['rating']}, final_price={r['final_price']}")


def main() -> None:
    show("Топ-3 з JSON (шлях str, знижка 10%):", clean_and_rank("sample_data.json", 3, coef=0.9))
    show("\nТоп-3 з CSV (Path, знижка 10%):", clean_and_rank(Path("sample_data.csv"), 3, coef=0.9))

    records = load_products("sample_data.json")
    normalized = clean_and_rank(records, top=100)
    products = [Product.from_dict(r) for r in normalized]
    print("\nНайкращий товар за порядком Product:", max(products))
    cheap = sort_products(products, "category", "price")[:3]
    print("За (category, price):", [p.name for p in cheap])

    print("\nВартість запасу за категоріями:", category_stock_value(normalized))


if __name__ == "__main__":
    main()
