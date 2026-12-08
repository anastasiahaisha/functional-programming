"""Невелика демонстрація (I/O окремо від ядра)."""

from core import add_book, add_genre, new_edition, set_available, update_book
from model import Author, Book, Catalog, make_meta


def main() -> None:
    author = Author(1, "Ліна Костенко", "Україна")
    book = Book(
        "978-1",
        "Маруся Чурай",
        author,
        frozenset({"поезія"}),
        metadata=make_meta(publisher="А-БА-БА-ГА-ЛА-МА-ГА"),
    )
    c1 = add_book(Catalog(), book)
    c2 = update_book(c1, "978-1", lambda b: add_genre(b, "класика"))
    c3 = update_book(c2, "978-1", lambda b: set_available(b, False))
    c4 = update_book(c3, "978-1", lambda b: new_edition(b, "2024"))
    for name, c in [("початковий", c1), ("+жанр", c2), ("позичена", c3), ("нове видання", c4)]:
        b = c.books[0]
        print(f"{name}: жанри={sorted(b.genres)}, доступна={b.available}, видання={b.edition}")
    print("c1 не змінився:", c1.books[0].genres == frozenset({"поезія"}))


if __name__ == "__main__":
    main()
