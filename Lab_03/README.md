# Лабораторна робота №3. Незмінні структури даних (immutability)

**Варіант 2 — Бібліотечний каталог.**

## Модель (`model.py`)
| Сутність | Реалізація |
|---|---|
| `Author(id, name, country)` | `@dataclass(frozen=True, slots=True)` |
| `Book(isbn, title, author, genres, available, edition, metadata)` | `@dataclass(frozen=True, slots=True)` |
| `Catalog(books)` | `@dataclass(frozen=True, slots=True)`, книги в `tuple` |
| жанри | `frozenset[str]` |
| метадані | `MappingProxyType` над **копією** словника (`freeze_meta` / `make_meta`) |

## Pure-оновлення (`core.py`)
`add_genre`, `remove_genre`, `set_available`, `with_metadata`, `new_edition`
(через `dataclasses.replace` та операції `frozenset`), а для каталогу —
`add_book`, `update_book` (конкатенація / перебудова `tuple`).
Запити: `available_books`, `books_by_genre`, `books_by_author`,
`genre_index` (кешується `lru_cache`, бо `Catalog` хешований).
Додатково: `freeze(obj)` — глибоке заморожування вкладених структур.

## Хешованість
`Author`, `Book` і `Catalog` хешовані. `MappingProxyType` **не** хешується, тому
поле `metadata` виключено з хешу: `field(default_factory=make_meta, hash=False)`.
У порівнянні (`==`) воно бере участь. Книга може бути елементом `set`,
ключем `dict`, а каталог — аргументом `lru_cache`.

## Структура
```
Lab_03/
  model.py            # frozen dataclasses
  core.py             # pure-оновлення, запити, freeze
  legacy_mutable.py   # мутабельна база для порівняння часу
  demo.py             # демонстрація
  tests/test_immutability.py
  tests/test_performance.py
  requirements.txt, mypy.ini, pyproject.toml, pytest.ini
```

## Запуск
```
python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pytest -q --durations=5 -s
mypy .
black --check . && ruff check .
python demo.py
```

## Вимірювання та висновок
`pytest --durations=5 -s` показує час тестів, а `test_performance.py` порівнює
20 000 оновлень (жанр + доступність) на мутабельних `dict` та на frozen-моделі.
На моїй машині мутабельний варіант був приблизно в 50–70 разів швидшим
(~0.002–0.003 с проти ~0.12–0.14 с), бо кожне pure-оновлення створює новий об'єкт.

**Переваги:** немає прихованих побічних ефектів, тести простіші (не потрібні
`deepcopy`), об'єкти хешовані (множини, ключі `dict`, `lru_cache`), безпечне
спільне читання.
**Накладні витрати:** додаткові виділення пам'яті та час на створення копій;
`MappingProxyType` — лише поверхнева незмінність і не хешується; `replace`
дорожчий за пряме присвоєння. Для каталогів розміру навчальних задач це
несуттєво, а виграш у передбачуваності важливіший.
