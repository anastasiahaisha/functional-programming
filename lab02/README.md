# Лабораторна робота №2. Функції вищого порядку, lambda, композиція

**Варіант 2 — Успішність студентів.**

## Що зроблено
Функціональний конвеєр над списком студентів без мутацій вхідних даних:

1. `enough_scores` — **filter**: студенти з достатньою кількістю оцінок;
2. `with_avg` — **map**: додає середній бал (`avg`) у новий словник;
3. `boost_group` — **map**: додає бонус до балу обраної групи;
4. `sort_by_avg_desc` — `sorted` за двома ключами: `avg` спадно, `id` зростання;
5. `take` — Top-N через `itertools.islice`;
6. `normalize_names` — **map**: імена у Title Case (виконується першим).

Конвеєр складається через `compose` у `build_pipeline` (функція вищого порядку,
що повертає налаштований обробник).

**reduce-агрегація** (`reduce_stats`): `count`, `sum_avg`, `group_avg`
(середній бал по кожній групі).

## Структура
```
lab02/
  core.py             # чисті функції: конвеєр, compose/pipe, reduce_stats
  app.py              # I/O і CLI: читання JSON, друк
  sample_data.json    # приклад вхідних даних
  tests/test_core.py  # pytest: Top-N, немутація, reduce, compose
  tests/test_app.py   # перевірка оболонки
  requirements.txt, pytest.ini, pyproject.toml
```

## Запуск
```
python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pytest -q
python app.py --top 3 --boost-group KN-21 --bonus 2.0
mypy core.py app.py tests
black --check . && ruff check .
```
Параметри CLI: `--data`, `--top`, `--min-scores`, `--boost-group`, `--bonus`.
