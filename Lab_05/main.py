"""Демонстрація (I/O окремо від streams.py)."""

import time

from streams import (
    first_n_primes,
    nth_prime,
    prime_gaps,
    prime_prefix_sums,
    prime_windows,
    primes_below,
    take,
    twin_primes,
)


def main() -> None:
    print("Перші 20 простих:", first_n_primes(20))
    print("Прості < 50:", list(primes_below(50)))
    print("Вікна по 3 сусідніх простих:", take(5, prime_windows(3)))
    print("Різниці сусідніх простих:", take(10, prime_gaps()))
    print("Прості-близнюки:", take(5, twin_primes()))
    print("Префіксні суми простих:", take(10, prime_prefix_sums()))
    start = time.perf_counter()
    value = nth_prime(10_000)
    print(f"10000-те просте: {value} ({time.perf_counter() - start:.3f} с)")


if __name__ == "__main__":
    main()
