"""Точка входу: запускає демонстрацію розрахунку зарплати.

Уся логіка — у core.py (чисте ядро), а print і час — в app.py (оболонка).
"""

from app import SAMPLE, run


def main() -> None:
    run(SAMPLE)


if __name__ == "__main__":
    main()