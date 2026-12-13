"""Предметний клас каталогу товарів: Product з @total_ordering."""

from functools import total_ordering
from typing import Any


@total_ordering
class Product:
    """Товар. Порядок: спочатку rating, потім price, потім name (за зростанням).

    Реалізовано лише __eq__ та __lt__, решту (<=, >, >=) додає @total_ordering.
    Для об'єктів інших типів обидва методи повертають NotImplemented.
    """

    def __init__(self, name: str, category: str, price: float, rating: float, stock: int) -> None:
        self.name = name
        self.category = category
        self.price = price
        self.rating = rating
        self.stock = stock

    def _key(self) -> tuple[float, float, str]:
        return (self.rating, self.price, self.name)

    def __repr__(self) -> str:
        return (
            f"Product({self.name!r}, {self.category!r}, {self.price}, "
            f"{self.rating}, {self.stock})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Product):
            return NotImplemented
        return self._key() == other._key()

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Product):
            return NotImplemented
        return self._key() < other._key()

    def __hash__(self) -> int:
        return hash(self._key())  # узгоджено з __eq__

    @classmethod
    def from_dict(cls, r: dict[str, Any]) -> "Product":
        return cls(
            str(r["name"]),
            str(r["category"]),
            float(r["price"]),
            float(r["rating"]),
            int(r["stock"]),
        )
