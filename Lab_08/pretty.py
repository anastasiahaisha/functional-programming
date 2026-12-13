"""Текстове представлення логічних виразів."""

from __future__ import annotations

from typing_extensions import assert_never

from model import And, Bool, Expr, Not, Or


def render(e: Expr) -> str:
    match e:
        case Bool(value=v):
            return str(v)
        case And(left=a, right=b):
            return f"({render(a)} and {render(b)})"
        case Or(left=a, right=b):
            return f"({render(a)} or {render(b)})"
        case Not(operand=x):
            return f"not {render(x)}"
        case _:
            assert_never(e)
