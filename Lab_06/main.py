"""Демонстрація надійного клієнта API (I/O окремо від ядра)."""

from closures import make_client, make_counter, make_flaky_api, make_logger


def main() -> None:
    log = make_logger("API", print)

    print("== Сценарій 1: два збої, потім успіх ==")
    transport = make_flaky_api(
        [TimeoutError("timeout"), ConnectionError("reset"), {"id": 7, "name": "Alice"}]
    )
    client = make_client(
        "https://api.example.com/v1",
        transport,
        attempts=4,
        delay=0.05,
        backoff=2.0,
        jitter=0.01,
        logger=log,
    )
    print("Результат:", client("users/7"))

    print("\n== Сценарій 2: усі спроби невдалі ==")
    broken = make_client(
        "https://api.example.com/v1",
        make_flaky_api([ConnectionError("down")] * 3),
        attempts=3,
        delay=0.01,
        logger=log,
    )
    try:
        broken("users/1")
    except ConnectionError as exc:
        print("Виняток після всіх спроб:", repr(exc))

    print("\n== Замикання-лічильник ==")
    counter = make_counter(10)
    print(counter(), counter(), counter())


if __name__ == "__main__":
    main()
