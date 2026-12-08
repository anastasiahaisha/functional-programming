"""Оболонка побічних ефектів: print, час. Ядро (core.py) лишається чистим."""

import time
from collections.abc import Callable, Iterable

from core import (
    Employee,
    PayrollResult,
    is_active,
    make_capped_bonus,
    make_payroll_processor,
    make_progressive_tax,
    personal_percent_bonus,
)

SAMPLE: list[Employee] = [
    {"id": 1, "name": "Олена", "hours": 160, "rate": 200.0, "bonus": 0.10, "status": "active"},
    {"id": 2, "name": "Іван", "hours": 120, "rate": 150.0, "bonus": 0.05, "status": "inactive"},
    {"id": 3, "name": "Марія", "hours": 170, "rate": 300.0, "bonus": 0.20, "status": "active"},
]


def render_report(result: PayrollResult, now: Callable[[], float]) -> str:
    lines = [f"Звіт згенеровано (unix time): {now():.0f}"]
    lines += [
        f"{p['name']}: брутто={p['gross']:.2f}, податок={p['tax']:.2f}, " f"на руки={p['net']:.2f}"
        for p in result["employees"]
    ]
    lines.append(f"Працівників: {result['count']}, до виплати: {result['total_net']:.2f}")
    return "\n".join(lines)


def run(employees: Iterable[Employee]) -> None:
    processor = make_payroll_processor(
        accept=is_active,
        bonus_policy=make_capped_bonus(personal_percent_bonus, cap=10_000),
        tax_policy=make_progressive_tax(((20_000.0, 0.15), (float("inf"), 0.25))),
    )
    print(render_report(processor(employees), now=time.time))


if __name__ == "__main__":
    run(SAMPLE)
