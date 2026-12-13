# Лабораторна робота №7. functools та operator

**Варіант 2 — Каталог товарів.**

## Що зроблено
Конвеєр обробки каталогу товарів у функціональному стилі, без великих циклів і без мутації вхідних даних.
Записи: `name`, `category`, `price`, `rating`, `stock`.

**Конвеєр `clean_and_rank(src, top=3, coef=1.0, min_stock=1)`:**
завантаження (`load_products`) → очищення назв і типів → відбір наявних товарів →
ціна з коефіцієнтом (`final_price = price * coef`) → ранжування `rating ↓, final_price ↑, name ↑` → Top-N.

| Вимога | Де реалізовано |
|---|---|
| `pipeline(value, *funcs)` через `functools.reduce` | `core.pipeline` |
| `functools.partial` (кілька етапів) | `mapf`, `filt`, `partial(in_stock, n)`, `partial(with_final_price, coef)`, `top_n`, `rank` |
| `operator` | `itemgetter` (гетери полів, багатоключове сортування), `methodcaller` (`strip`, `lower`, `title`), `attrgetter` (`sort_products`) |
| `@singledispatch` | `loaders.load_products`: `str`, `Path`, відкритий файл (`io.TextIOBase`), `list`, `tuple` |
| JSON і CSV | рядок, шлях і файл визначають формат за вмістом (`[` — JSON, інакше CSV із заголовком) |
| `@total_ordering` | `models.Product` (`rating`, `price`, `name`), `NotImplemented` для чужих типів |
| `reduce`-агрегація | `core.category_stock_value` — вартість запасу по категоріях |

## Структура
```
Lab_07/
  core.py             # конвеєр, partial, operator, reduce
  loaders.py          # load_products (singledispatch)
  models.py           # Product (total_ordering)
  main.py             # демонстрація (print лише тут)
  sample_data.json
  sample_data.csv
  tests/test_lab07.py
  README.md, requirements.txt, mypy.ini, pyproject.toml, pytest.ini, .gitignore
```

## Запуск
```
python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pytest -q
mypy .
black --check . && ruff check .
python main.py
```

## Нотатки
- Сортування за кількома критеріями виконано стабільними проходами `sorted` з `itemgetter`
  (спершу за `name`, потім за `final_price`, потім за `rating` у зворотному порядку), без lambda.
- `Product.__eq__` порівнює за ключем `(rating, price, name)`, тому `__hash__` обчислюється від того ж ключа.
- Багаторядковий рядок трактується як CSV-текст, однорядковий без `[` — як шлях до файлу.
- `singledispatch` дивиться лише на тип першого аргументу.
