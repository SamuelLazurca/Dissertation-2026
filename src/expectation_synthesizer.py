from dataclasses import dataclass
from typing import Any

from semantic_classes import *
from test_classes import *


@dataclass(frozen=True)
class ExpectationPlan:
    kind: str
    expr: Any
    left: Any | None = None
    right: Any | None = None


class ExpectationSynthesizer:
    def _expr_key(self, expr: Any) -> str:
        return repr(expr)

    def _add_unique(self, items: list[Any], item: Any, seen: set[str]) -> None:
        key = self._expr_key(item)
        if key not in seen:
            seen.add(key)
            items.append(item)

    def _is_boolean_expr(self, expr: Any) -> bool:
        return isinstance(expr, (BinOp, UnOp, BoolConst, ParamRef, SnapshotRef, Sender, Value, Balance, TxOrigin, BlockNumber, Timestamp, ResultRef, GetterCall, StorageRead, GenericCall, MemberAccess))

    def classify_expectation(self, expr: Any) -> ExpectationPlan:
        if isinstance(expr, BinOp):
            if expr.op == BinaryOp.AND:
                return ExpectationPlan(kind="and", expr=expr, left=expr.left, right=expr.right)
            if expr.op == BinaryOp.OR:
                return ExpectationPlan(kind="or", expr=expr, left=expr.left, right=expr.right)
            if expr.op == BinaryOp.IMPLIES:
                return ExpectationPlan(kind="implies", expr=expr, left=expr.left, right=expr.right)
            if expr.op == BinaryOp.EQ:
                return ExpectationPlan(kind="eq", expr=expr, left=expr.left, right=expr.right)
        if isinstance(expr, UnOp) and expr.op == UnaryOp.NOT:
            return ExpectationPlan(kind="not", expr=expr, left=expr.expr)
        return ExpectationPlan(kind="bool", expr=expr)

    def synthesize(self, objective: FunctionObjective) -> list[Any]:
        expectations: list[Any] = []
        seen: set[str] = set()

        for expr in objective.success_objective.expectations or []:
            self._lower_expr(expr, expectations, seen)

        return expectations

    def _lower_expr(self, expr: Any, expectations: list[Any], seen: set[str]) -> None:
        plan = self.classify_expectation(expr)

        if plan.kind == "and":
            self._lower_expr(plan.left, expectations, seen)
            self._lower_expr(plan.right, expectations, seen)
            return

        if plan.kind == "eq":
            self._add_unique(expectations, AssertEq(left=plan.left, right=plan.right), seen)
            return

        if plan.kind in {"or", "implies", "not"}:
            self._add_unique(expectations, AssertTrue(expr=expr), seen)
            return

        if self._is_boolean_expr(expr):
            self._add_unique(expectations, AssertTrue(expr=expr), seen)
            return

        self._add_unique(expectations, AssertTrue(expr=expr), seen)
