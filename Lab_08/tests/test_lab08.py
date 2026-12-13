from dataclasses import FrozenInstanceError
from itertools import product

import pytest

from evaluator import Rule, count_op, eval_expr, evaluate_all, simplify
from model import And, Bool, Expr, Not, OpName, Or
from pretty import render

T = Bool(True)
F = Bool(False)


@pytest.mark.parametrize("value", [True, False])
def test_bool_and_not(value: bool) -> None:
    assert eval_expr(Bool(value)) is value
    assert eval_expr(Not(Bool(value))) is not value


@pytest.mark.parametrize("a,b", list(product([True, False], repeat=2)))
def test_truth_table(a: bool, b: bool) -> None:
    assert eval_expr(And(Bool(a), Bool(b))) is (a and b)
    assert eval_expr(Or(Bool(a), Bool(b))) is (a or b)


def test_nested() -> None:
    assert eval_expr(And(Or(T, F), Not(F))) is True
    assert eval_expr(Not(Or(And(T, T), F))) is False


def test_render() -> None:
    assert render(And(Or(T, F), Not(F))) == "((True or False) and not False)"


@pytest.mark.parametrize(
    "expr,expected",
    [
        (Not(Not(T)), T),
        (And(T, F), F),
        (Or(F, F), F),
        (Or(Not(F), F), T),
        (And(Not(Not(F)), T), F),
    ],
)
def test_simplify(expr: Expr, expected: Expr) -> None:
    assert simplify(expr) == expected
    assert eval_expr(simplify(expr)) is eval_expr(expr)


def test_simplify_does_not_mutate() -> None:
    expr = Not(Not(T))
    simplify(expr)
    assert expr == Not(Not(T))


@pytest.mark.parametrize("op,expected", [("and", 1), ("or", 1), ("not", 2)])
def test_count_op(op: OpName, expected: int) -> None:
    assert count_op(And(Or(T, Not(F)), Not(T)), op) == expected


def test_deep_tree() -> None:
    expr: Expr = T
    for _ in range(100):
        expr = Not(expr)
    assert eval_expr(expr) is True
    assert simplify(expr) == T


def test_nodes_are_immutable() -> None:
    with pytest.raises(FrozenInstanceError):
        T.value = False  # type: ignore[misc]


def test_protocol() -> None:
    assert evaluate_all([Rule("a", T), Rule("b", Not(T))]) == [True, False]
    assert evaluate_all([]) == []


def test_unknown_node() -> None:
    with pytest.raises(AssertionError):
        eval_expr("True")  # type: ignore[arg-type]
