# Лабораторна робота №4. Рекурсія та мемоізація в Python

**Варіант 2 — Факторіал і біноміальні коефіцієнти.**

## Що зроблено (`algorithms.py`)
| Функція | Опис |
|---|---|
| `factorial(n)` | рекурсивно: база `n <= 1 -> 1`, крок `n * factorial(n-1)` |
| `factorial_acc(n, acc)` | псевдо-tail-рекурсія (демонстрація відсутності TCO) |
| `factorial_iter(n)` | ітеративний аналог |
| `binomial(n, k)` | правило Паскаля `C(n,k)=C(n-1,k-1)+C(n-1,k)`, `@lru_cache` |
| `binomial_naive(n, k)` | те саме без кешу (для порівняння часу) |
| `binomial_iter(n, k)` | ітеративна мультиплікативна формула |
| `binomial_via_factorial` | `n!/(k!(n-k)!)` для перехресної перевірки |

Бази: `C(n,0)=C(n,n)=1`, `0!=1!=1`. Некоректні аргументи: `ValueError`
(від'ємні, `k > n`) та `TypeError` (не `int`). Усі функції чисті.

## Структура
```
Lab_04/
  algorithms.py
  app.py                      # демонстрація і вимірювання часу (I/O)
  tests/test_factorial.py
  tests/test_binomial.py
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
python app.py
```

## Ліміт рекурсії та відсутність TCO
CPython має ліміт глибини стека (`sys.getrecursionlimit()`, зазвичай 1000);
при перевищенні виникає `RecursionError`. Оптимізації хвостових викликів (TCO)
у CPython немає за задумом розробників, тому навіть `factorial_acc` з
акумулятором використовує стільки ж кадрів стека, скільки й звичайна рекурсія
(тести це показують: `factorial(10_000)` і `factorial_acc(10_000)` падають).
Піднімати ліміт через `sys.setrecursionlimit` ризиковано (можливе аварійне
завершення інтерпретатора).

**Коли ітерація безпечніша:** коли глибина залежить від вхідних даних і може
бути великою (`n` у тисячі). `factorial_iter(10_000)` та
`binomial_iter(5000, 2500)` працюють, а `binomial(5000, 2500)` дає `RecursionError`
(глибина мемоізованої рекурсії — O(n)).

## Мемоізація та вимірювання часу
`binomial` кешується через `@lru_cache(maxsize=None, typed=True)`: різних станів
`(n, k)` лише O(n·k), тому час стає поліноміальним замість експоненційного.
`typed=True` потрібен, щоб `binomial(3.0, 1)` не повертав кеш від `binomial(3, 1)`
і валідація типів спрацьовувала. Демонстрація `cache_info()` / `cache_clear()` —
в `app.py` та `tests/test_binomial.py`.

Типовий результат `python app.py` (секунди; ваші числа відрізнятимуться):

| n | naive | lru_cache | iterative |
|---|---|---|---|
| 16 | 0.0011 | 0.00004 | 0.000004 |
| 20 | 0.0153 | 0.00005 | 0.000005 |
| 22 | 0.0621 | 0.00011 | 0.000007 |

Наївна версія росте приблизно вдвічі на кожні +1 до `n` (експонента), версія з
кешем майже не змінюється. Рекурсивний `factorial(900)` приблизно в 1.5 раза
повільніший за ітеративний через накладні витрати викликів.
