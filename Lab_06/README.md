# Лабораторна робота №6. Замикання та декоратори як HOF

**Варіант 2 — Надійний клієнт зовнішнього API.**

## Що зроблено
Клієнт нестабільного API, який повторює запит при `TimeoutError` / `ConnectionError`
(експоненційний backoff + jitter) і вимірює загальний час виконання.

### Замикання (`closures.py`)
| Функція | Що утримує |
|---|---|
| `make_counter(start, step)` | змінний стан через `nonlocal` |
| `make_logger(prefix, sink)` | префікс і приймач логів (ін'єкція залежності) |
| `make_endpoint(base_url, default_params)` | конфігурацію endpoint; повертає `build(path, **params)` |
| `make_flaky_api(script)` | позицію в сценарії збоїв (`nonlocal`): винятки кидаються, словники повертаються |
| `make_client(...)` | збирає endpoint + `@reliable` у готовий клієнт |

### Декоратори (`decorators.py`)
Усі з `functools.wraps`, типізовані через `ParamSpec`/`TypeVar`.
- `timed(label, unit, logger, clock)` — час виконання; лог у `finally`, тож і при винятку.
- `retries(attempts, exceptions, delay, backoff, jitter, sleep, rand, logger)` —
  затримка перед наступною спробою: `delay * backoff**(i-1) + rand() * jitter`.
  Після останньої невдалої спроби піднімається останній виняток.
- `reliable(...)` — композиція `@timed` поверх `@retries`.

## Залежності ін'єктуються
`clock`, `sleep`, `rand`, `logger` передаються як `Callable`. Тому тести
детерміновані: реального `sleep` немає, jitter перевіряється підміненим `rand`,
час — підміненим `clock`.

## Порядок декораторів
Декоратори застосовуються знизу вгору. У `reliable` таймер зовнішній, тому він
вимірює загальний час **разом з усіма повторами**. Якби `@retries` стояв зовні,
таймер вимірював би лише одну спробу.

## Структура
```
Lab_06/
  closures.py
  decorators.py
  main.py                  # демонстрація (print лише тут)
  tests/test_timed.py
  tests/test_retries.py
  tests/test_closures.py
  tests/test_client.py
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

## Що перевіряють тести (35)
Таймінг із фейковим годинником і логером (одиниці `s`/`ms`/`us`, лог при винятку),
ретраї без сну (успіх на 3-й спробі, backoff `[1, 2, 4]`, детермінований jitter,
`attempts=1`, винятки поза списком не повторюються, невірні параметри),
стан замикань (незалежні лічильники, endpoint, сценарій API), інтеграція
клієнта та збереження `__name__`, `__doc__`, `__wrapped__` після декорування.
