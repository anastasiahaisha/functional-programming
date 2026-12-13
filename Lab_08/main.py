"""Демонстрація лабораторної №8 (print лише тут)."""

from evaluator import Rule, count_op, eval_expr, evaluate_all, simplify
from model import And, Bool, Expr, Not, OpName, Or
from pretty import render


def main() -> None:
    ast: Expr = And(Or(Bool(True), Bool(False)), Not(Bool(False)))
    print("Вираз:     ", render(ast))
    print("Результат: ", eval_expr(ast))

    noisy: Expr = Or(Not(Not(Bool(False))), And(Bool(True), Not(Bool(True))))
    print("\nДо спрощення:   ", render(noisy))
    print("Після спрощення:", render(simplify(noisy)))

    ops: tuple[OpName, ...] = ("and", "or", "not")
    print("\nОперації:", {op: count_op(noisy, op) for op in ops})

    rules = [Rule("перше", ast), Rule("друге", noisy)]
    for rule, result in zip(rules, evaluate_all(rules)):
        print(f"Правило «{rule.name}»: {result}")


if __name__ == "__main__":
    main()
