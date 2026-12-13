"""Чисті функції над Expr: обчислення, спрощення та статистика."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from typing_extensions import assert_never

from model import And, Bool, Evaluable, Expr, Not, OpName, Or


def eval_expr(e: Expr) -> bool:
    """Обчислює логічний вираз."""
    match e:
        case Bool(value=v):
            return v
        case And(left=a, right=b):
            return eval_expr(a) and eval_expr(b)
        case Or(left=a, right=b):
            return eval_expr(a) or eval_expr(b)
        case Not(operand=x):
            return not eval_expr(x)
        case _:
            assert_never(e)


def simplify(e: Expr) -> Expr:
    """Спрощує вираз за законами булевої алгебри, не змінюючи вхідне дерево.

    Прибирає подвійне заперечення, константи в And/Or та однакові операнди.
    """
    match e:
        case Bool():
            return e
        case Not(operand=x):
            match simplify(x):
                case Bool(value=v):
                    return Bool(not v)
                case Not(operand=inner):
                    return inner
                case s:
                    return Not(s)
        case And(left=a, right=b):
            match simplify(a), simplify(b):
                case (Bool(value=False), _) | (_, Bool(value=False)):
                    return Bool(False)
                case (Bool(value=True), other) | (other, Bool(value=True)):
                    return other
                case (x, y) if x == y:
                    return x
                case (x, y):
                    return And(x, y)
        case Or(left=a, right=b):
            match simplify(a), simplify(b):
                case (Bool(value=True), _) | (_, Bool(value=True)):
                    return Bool(True)
                case (Bool(value=False), other) | (other, Bool(value=False)):
                    return other
                case (x, y) if x == y:
                    return x
                case (x, y):
                    return Or(x, y)
        case _:
            assert_never(e)


def count_op(e: Expr, op: OpName) -> int:
    """Рахує, скільки разів операція трапляється в дереві."""
    match e:
        case Bool():
            return 0
        case And(left=a, right=b):
            return (op == "and") + count_op(a, op) + count_op(b, op)
        case Or(left=a, right=b):
            return (op == "or") + count_op(a, op) + count_op(b, op)
        case Not(operand=x):
            return (op == "not") + count_op(x, op)
        case _:
            assert_never(e)


@dataclass(frozen=True)
class Rule:
    """Іменоване правило; відповідає протоколу Evaluable без наслідування."""

    name: str
    expr: Expr

    def evaluate(self) -> bool:
        return eval_expr(self.expr)


def evaluate_all(items: Iterable[Evaluable]) -> list[bool]:
    return [item.evaluate() for item in items]
