"""ADT логічних виразів: Expr = Bool | And | Or | Not."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Protocol, TypeAlias

OpName: TypeAlias = Literal["and", "or", "not"]


@dataclass(frozen=True)
class Bool:
    value: bool


@dataclass(frozen=True)
class And:
    left: Expr
    right: Expr


@dataclass(frozen=True)
class Or:
    left: Expr
    right: Expr


@dataclass(frozen=True)
class Not:
    operand: Expr


Expr: TypeAlias = Bool | And | Or | Not


class Evaluable(Protocol):
    """Структурний контракт: будь-який об'єкт, який можна обчислити до bool."""

    def evaluate(self) -> bool: ...
