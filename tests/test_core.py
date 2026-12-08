from copy import deepcopy

import pytest

from core import (
    Employee,
    compose,
    is_active,
    make_capped_bonus,
    make_flat_bonus,
    make_flat_tax,
    make_multiplier,
    make_payroll_processor,
    make_progressive_tax,
    personal_percent_bonus,
    process_payroll_pure,
    stamp_payslip,
    with_payslip,
)


@pytest.fixture
def sample_employees() -> list[Employee]:
    return [
        {"id": 1, "name": "A", "hours": 100, "rate": 10.0, "bonus": 0.1, "status": "active"},
        {"id": 2, "name": "B", "hours": 50, "rate": 20.0, "bonus": 0.0, "status": "inactive"},
        {"id": 3, "name": "C", "hours": 10, "rate": 100.0, "bonus": 0.5, "status": "active"},
    ]


def test_referential_transparency(sample_employees: list[Employee]) -> None:
    r1 = process_payroll_pure(sample_employees, tax_rate=0.2)
    r2 = process_payroll_pure(sample_employees, tax_rate=0.2)
    assert r1 == r2


def test_no_mutation(sample_employees: list[Employee]) -> None:
    original = deepcopy(sample_employees)
    process_payroll_pure(sample_employees, tax_rate=0.2)
    assert sample_employees == original


def test_with_payslip_returns_new_object(sample_employees: list[Employee]) -> None:
    e = sample_employees[0]
    paid = with_payslip(e, 1000.0, 100.0, 220.0)
    assert paid is not e and "net" not in e
    assert paid["gross"] == 1100.0 and paid["net"] == 880.0


def test_only_active_and_values(sample_employees: list[Employee]) -> None:
    r = process_payroll_pure(sample_employees, tax_rate=0.2)
    assert r["count"] == 2
    # A: 1000 + 100 = 1100, tax 220, net 880; C: 1000 + 500 = 1500, tax 300, net 1200
    assert r["total_gross"] == pytest.approx(2600.0)
    assert r["total_tax"] == pytest.approx(520.0)
    assert r["total_net"] == pytest.approx(2080.0)


def test_callable_policies(sample_employees: list[Employee]) -> None:
    processor = make_payroll_processor(
        accept=lambda e: e["hours"] >= 50,  # беремо A і B
        bonus_policy=make_flat_bonus(100.0),
        tax_policy=make_flat_tax(0.1),
    )
    r = processor(sample_employees)
    # A: 1000+100=1100; B: 1000+100=1100 -> gross 2200, tax 220
    assert r["count"] == 2
    assert r["total_gross"] == pytest.approx(2200.0)
    assert r["total_net"] == pytest.approx(1980.0)


def test_capped_bonus(sample_employees: list[Employee]) -> None:
    capped = make_capped_bonus(personal_percent_bonus, cap=200.0)
    assert capped(sample_employees[2], 1000.0) == 200.0
    assert capped(sample_employees[0], 1000.0) == 100.0


def test_progressive_tax() -> None:
    tax = make_progressive_tax(((1000.0, 0.1), (float("inf"), 0.2)))
    assert tax(500.0) == pytest.approx(50.0)
    assert tax(1500.0) == pytest.approx(100.0 + 100.0)
    assert tax(0.0) == 0.0


def test_is_active(sample_employees: list[Employee]) -> None:
    assert [is_active(e) for e in sample_employees] == [True, False, True]


def test_compose_and_multiplier() -> None:
    f = compose(make_multiplier(3), make_multiplier(2))
    assert f(5) == 30


def test_stamp_payslip_with_injected_time(sample_employees: list[Employee]) -> None:
    r = process_payroll_pure(sample_employees, tax_rate=0.2)
    slip, ts = stamp_payslip(r["employees"][0], now=lambda: 123.0)
    assert ts == 123.0 and slip is r["employees"][0]
