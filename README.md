# Лабораторна робота №1. Основи функціонального програмування у Python

**Варіант 2 — Розрахунок заробітної плати.**

## Що зроблено
Обчислення зарплати активних працівників: базова оплата (години × ставка), бонус, податок.
Вхідні записи не змінюються — повертаються нові об'єкти з полями
`base_pay`, `bonus_amount`, `gross`, `tax`, `net`.

## Структура
```
lab01/
  core.py            # ЧИСТЕ ЯДРО: без I/O, глобалів і мутацій
  app.py             # оболонка ефектів: print, час (time.time), render_report
  tests/test_core.py # pytest: прозорість, немутація, Callable-політики
  requirements.txt   # pytest, mypy, black, ruff
  pytest.ini, pyproject.toml
```

## Чисті функції предметної області
`base_pay`, `is_active`, `personal_percent_bonus`, `with_payslip`, `compute_payslip`.

## Політики через `typing.Callable`
- `AcceptFn = Callable[[Employee], bool]` — хто потрапляє у відомість
- `BonusFn = Callable[[Employee, float], float]` — правило бонусу
- `TaxFn = Callable[[float], float]` — правило оподаткування

Фабрики політик: `make_flat_tax`, `make_progressive_tax`, `make_flat_bonus`,
`make_capped_bonus`. Функція вищого порядку: `make_payroll_processor(...)`
повертає налаштований обробник. Додатково: `compose`, `make_multiplier`.
Час передається ззовні (`stamp_payslip(payslip, now)`).

## Запуск
```
python -m venv .venv
.venv\Scripts\activate        # Windows (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python app.py                 # демонстраційний звіт
pytest -q                     # тести
mypy --strict core.py app.py tests
black --check . && ruff check .
```
