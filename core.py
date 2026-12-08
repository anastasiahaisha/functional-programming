"""Чисте ядро: розрахунок заробітної плати (варіант 2).

У цьому модулі немає I/O, глобального стану, time/random та мутацій
вхідних даних. Усі параметри передаються явно.
"""

from collections.abc import Callable, Iterable
from typing import TypedDict, TypeVar


class Employee(TypedDict):
    id: int
    name: str
    hours: float
    rate: float
    bonus: float  # персональний відсоток бонусу від базової оплати (0.1 = 10%)
    status: str  # "active" / "inactive"


class PaidEmployee(Employee):
    base_pay: float
    bonus_amount: float
    gross: float
    tax: float
    net: float


class PayrollResult(TypedDict):
    count: int
    total_gross: float
    total_tax: float
    total_net: float
    employees: list[PaidEmployee]


# --- Типи політик (typing.Callable) ---
AcceptFn = Callable[[Employee], bool]  # (працівник) -> чи враховувати
BonusFn = Callable[[Employee, float], float]  # (працівник, база) -> бонус
TaxFn = Callable[[float], float]  # (брутто) -> сума податку
PayrollFn = Callable[[Iterable[Employee]], PayrollResult]

A = TypeVar("A")
B = TypeVar("B")
C = TypeVar("C")


# --- Чисті функції предметної області ---
def base_pay(employee: Employee) -> float:
    """Базова оплата = години * ставка."""
    return employee["hours"] * employee["rate"]


def is_active(employee: Employee) -> bool:
    return employee["status"] == "active"


def personal_percent_bonus(employee: Employee, base: float) -> float:
    """Бонус за персональним відсотком із запису працівника."""
    return base * employee["bonus"]


def with_payslip(employee: Employee, base: float, bonus_amount: float, tax: float) -> PaidEmployee:
    """Повертає НОВИЙ запис із розрахунком; вхідний не змінюється."""
    gross = base + bonus_amount
    return {
        **employee,
        "base_pay": base,
        "bonus_amount": bonus_amount,
        "gross": gross,
        "tax": tax,
        "net": gross - tax,
    }


def compute_payslip(employee: Employee, bonus_policy: BonusFn, tax_policy: TaxFn) -> PaidEmployee:
    base = base_pay(employee)
    bonus_amount = bonus_policy(employee, base)
    tax = tax_policy(base + bonus_amount)
    return with_payslip(employee, base, bonus_amount, tax)


# --- Фабрики політик (функції вищого порядку) ---
def make_flat_tax(rate: float) -> TaxFn:
    return lambda gross: gross * rate


def make_progressive_tax(brackets: tuple[tuple[float, float], ...]) -> TaxFn:
    """brackets: ((верхня_межа, ставка), ...) у зростаючому порядку.

    Для останньої межі використовуйте float("inf").
    """

    def tax(gross: float) -> float:
        lowers = (0.0, *(upper for upper, _ in brackets[:-1]))
        return sum(
            (min(gross, upper) - lower) * rate
            for lower, (upper, rate) in zip(lowers, brackets)
            if gross > lower
        )

    return tax


def make_flat_bonus(amount: float) -> BonusFn:
    return lambda employee, base: amount


def make_capped_bonus(inner: BonusFn, cap: float) -> BonusFn:
    """Обмежує будь-яку політику бонусу зверху."""
    return lambda employee, base: min(inner(employee, base), cap)


def make_multiplier(k: int) -> Callable[[int], int]:
    return lambda x: x * k


def compose(f: Callable[[B], C], g: Callable[[A], B]) -> Callable[[A], C]:
    return lambda x: f(g(x))


# --- Головна фабрика обробника ---
def make_payroll_processor(
    *,
    accept: AcceptFn,
    bonus_policy: BonusFn,
    tax_policy: TaxFn,
) -> PayrollFn:
    """Повертає налаштований обробник зарплатної відомості."""

    def process(employees: Iterable[Employee]) -> PayrollResult:
        paid = [compute_payslip(e, bonus_policy, tax_policy) for e in employees if accept(e)]
        return {
            "count": len(paid),
            "total_gross": sum(p["gross"] for p in paid),
            "total_tax": sum(p["tax"] for p in paid),
            "total_net": sum(p["net"] for p in paid),
            "employees": paid,
        }

    return process


def process_payroll_pure(employees: Iterable[Employee], *, tax_rate: float) -> PayrollResult:
    """Проста версія (Завдання 1): усі параметри явні, без глобалів."""
    return make_payroll_processor(
        accept=is_active,
        bonus_policy=personal_percent_bonus,
        tax_policy=make_flat_tax(tax_rate),
    )(employees)


def stamp_payslip(payslip: PaidEmployee, now: Callable[[], float]) -> tuple[PaidEmployee, float]:
    """Інʼєкція залежності: час приходить ззовні (Завдання 3)."""
    return payslip, now()
