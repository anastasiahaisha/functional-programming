# Лабораторна робота №8. Алгебраїчні типи даних «по-Python’івськи»

**Варіант 2 — Логічні вирази.**

## Модель
`Expr = Bool | And | Or | Not` — сума типів із незмінних `@dataclass(frozen=True)`.

| Вимога | Де реалізовано |
|---|---|
| `TypeAlias` / `Union` | `model.Expr` |
| `Literal["and", "or", "not"]` | `model.OpName`, використано в `evaluator.count_op` |
| `Protocol` | `model.Evaluable`; йому відповідає `evaluator.Rule` |
| `match/case`, чисті функції | `eval_expr`, `simplify`, `count_op`, `render` |
| Перевірка повноти варіантів | `assert_never` у кожному `match` по `Expr` |

## Приклад
```python
ast = And(Or(Bool(True), Bool(False)), Not(Bool(False)))
render(ast)     # "((True or False) and not False)"
eval_expr(ast)  # True
```

## Запуск
```
python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python main.py
pytest -q
mypy --strict .
black --check . && ruff check .
```

## Перевірте себе
- **`str` замість `Expr`:** mypy забороняє це (помилка `arg-type`).
- **Оператор, якого немає в `Literal`:** `count_op(ast, "xor")` mypy відхиляє.
- **Новий вузол `Xor` без оновлення функцій:** після додавання його в `Expr` mypy вкаже
  на кожен `assert_never`. Сам прапорець `--strict-equality` цього не перевіряє.
