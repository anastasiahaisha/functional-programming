# Лабораторна робота №5. Ліниві обчислення: генератори та itertools

**Варіант 2 — Прості числа.**

## Що зроблено (`streams.py`)
| Функція | Опис |
|---|---|
| `naturals(start)` | нескінченний потік натуральних (`yield from count`) |
| `take(n, it)` / `drop(n, it)` | універсальні утиліти на `islice` |
| `sliding_window(it, k)` | ковзні вікна на `deque(maxlen=k)`, без матеріалізації |
| `primes()` | нескінченний потік простих: **інкрементальне решето Ератосфена** (генератор, словник «найближче складене → прості множники») |
| `primes_trial_division(candidates)` | альтернатива: перебір дільників на `takewhile` |
| `first_n_primes(n)`, `nth_prime(n)` | перші N простих / N-те просте |
| `primes_below(limit)` | ліниві прості < limit (`takewhile`) |
| `prime_windows(k)` | вікна k сусідніх простих (`sliding_window`) |
| `prime_gaps()`, `twin_primes()` | різниці сусідніх простих (`starmap`), близнюки |
| `prime_prefix_sums()` | префіксні суми простих (`accumulate`) |

Використані засоби `itertools`: `count`, `islice`, `takewhile`, `accumulate`, `starmap`.
Власні генератори з `yield`/`yield from`: `naturals`, `primes`, `_windows`, `primes_trial_division`.

## Лінивість
Нічого не обчислюється при створенні потоку. Нескінченні потоки завжди
обмежуються `take`/`islice`/`takewhile`; `list` використовується лише для
фінального результату й у тестах. `tests/test_laziness.py` перевіряє, що з
джерела взято рівно стільки елементів, скільки запитано (`take(5)` → 5,
вікна `k=4`, 3 штуки → 6, перші 5 простих → кандидати лише до 11).

## Крайні випадки
порожнє джерело, `n=0`, `k` більше довжини (порожній результат),
`k <= 0` і `n < 0` (`ValueError` одразу, без початку ітерації), числа < 2
серед кандидатів.

## Структура
```
Lab_05/
  streams.py
  main.py                  # демонстрація (I/O)
  tests/test_streams_basic.py
  tests/test_primes.py
  tests/test_laziness.py
  requirements.txt, mypy.ini, pyproject.toml, pytest.ini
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
