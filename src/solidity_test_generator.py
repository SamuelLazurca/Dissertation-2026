from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from semantic_classes import *
from test_classes import *


@dataclass(frozen=True)
class RenderedTest:
    name: str
    body: str


class SolidityTestGenerator:
    def __init__(self):
        self.target_var = "target"

    def generate(self, objective: FunctionObjective, test_cases: list[TestCase]) -> str:
        parts: list[str] = []
        parts.append("// SPDX-License-Identifier: UNLICENSED")
        parts.append("pragma solidity ^0.8.13;")
        parts.append("")
        parts.append("import \"forge-std/Test.sol\";")
        parts.append(f"import \"../src/{objective.contract_name}.sol\";")
        parts.append("")
        parts.append(f"contract {objective.contract_name}GeneratedTest is Test {{")
        parts.append(f"    {objective.contract_name} internal {self.target_var};")
        parts.append("")
        parts.append("    function setUp() public {")
        parts.append(f"        {self.target_var} = new {objective.contract_name}();")
        parts.append("    }")
        parts.append("")

        for test_case in test_cases:
            parts.extend(self._render_test_case(objective, test_case))
            parts.append("")

        parts.append("}")
        return "\n".join(parts).rstrip() + "\n"

    def generate_many(self, contract_name: str, objectives_and_cases: list[tuple[FunctionObjective, list[TestCase]]]) -> str:
        parts: list[str] = []
        parts.append("// SPDX-License-Identifier: UNLICENSED")
        parts.append("pragma solidity ^0.8.13;")
        parts.append("")
        parts.append("import \"forge-std/Test.sol\";")
        parts.append(f"import \"../src/{contract_name}.sol\";")
        parts.append("")
        parts.append(f"contract {contract_name}GeneratedTest is Test {{")
        parts.append(f"    {contract_name} internal {self.target_var};")
        parts.append("")
        parts.append("    function setUp() public {")
        parts.append(f"        {self.target_var} = new {contract_name}();")
        parts.append("    }")
        parts.append("")

        for objective, test_cases in objectives_and_cases:
            for test_case in test_cases:
                parts.extend(self._render_test_case(objective, test_case))
                parts.append("")

        parts.append("}")
        return "\n".join(parts).rstrip() + "\n"

    def write(self, objective: FunctionObjective, test_cases: list[TestCase], output_path: str | Path) -> Path:
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(self.generate(objective, test_cases), encoding="utf-8")
        return output

    def write_many(self, contract_name: str, objectives_and_cases: list[tuple[FunctionObjective, list[TestCase]]], output_path: str | Path) -> Path:
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(self.generate_many(contract_name, objectives_and_cases), encoding="utf-8")
        return output

    def _render_test_case(self, objective: FunctionObjective, test_case: TestCase) -> list[str]:
        lines: list[str] = []
        params = ", ".join(self._render_param_signature(param) for param in objective.param_names)
        lines.append(f"    function {test_case.name}({params}) public {{")

        actors = self._collect_actor_names(test_case)
        actor_lines = self._render_actor_declarations(actors)
        if actor_lines:
            lines.extend(actor_lines)
            lines.append("")

        preconditions = self._render_preconditions(test_case.preconditions)
        if preconditions:
            lines.extend(preconditions)
            lines.append("")

        setup_lines = self._render_setup(test_case.setup)
        if setup_lines:
            lines.extend(setup_lines)
            lines.append("")

        snapshot_lines = self._render_snapshots(objective.snapshots)
        if snapshot_lines:
            lines.extend(snapshot_lines)
            lines.append("")

        pre_action_lines, post_action_lines = self._split_expectations(test_case.expectations)
        if pre_action_lines:
            lines.extend(pre_action_lines)
            lines.append("")

        action_line = self._render_action(test_case.action)
        if action_line:
            lines.append(action_line)
            lines.append("")

        if post_action_lines:
            lines.extend(post_action_lines)

        lines.append("    }")
        return lines

    def _render_param_signature(self, param: Any) -> str:
        param_name = getattr(param, "param_name", getattr(param, "name", "param"))
        param_type = getattr(param, "param_type", getattr(param, "type", "uint256"))
        return f"{param_type} {param_name}"

    def _collect_actor_names(self, test_case: TestCase) -> list[str]:
        names: list[str] = []
        for actor in getattr(test_case, "actors", []) or []:
            actor_name = getattr(actor, "name", None)
            if actor_name and actor_name not in names:
                names.append(actor_name)

        if not names:
            names.append("sender")
        return names

    def _render_actor_declarations(self, actor_names: list[str]) -> list[str]:
        lines: list[str] = []
        for actor_name in actor_names:
            lines.append(f"        address {actor_name} = makeAddr(\"{actor_name}\");")
        return lines

    def _render_preconditions(self, preconditions: list[Any]) -> list[str]:
        lines: list[str] = []
        for precondition in preconditions or []:
            if isinstance(precondition, Assume):
                lines.append(f"        vm.assume({self._render_expr(precondition.expr)});")
            elif isinstance(precondition, ExpectRevert):
                lines.append("        vm.expectRevert();")
        return lines

    def _render_setup(self, setup_items: list[Any]) -> list[str]:
        lines: list[str] = []
        for item in setup_items or []:
            if isinstance(item, MintSetup):
                lines.append(
                    f"        {self.target_var}.mint({self._render_expr(item.to)}, {self._render_expr(item.amount)});"
                )
            elif isinstance(item, ApproveSetup):
                lines.append(
                    f"        vm.prank({self._render_expr(item.owner)});"
                )
                lines.append(
                    f"        {self.target_var}.approve({self._render_expr(item.spender)}, {self._render_expr(item.amount)});"
                )
            elif isinstance(item, EthBalanceSetup):
                lines.append(f"        vm.deal({self._render_expr(item.account)}, {self._render_expr(item.amount)});")
            else:
                lines.append(f"        // unsupported setup: {item}")
        return lines

    def _render_snapshots(self, snapshots: list[Any]) -> list[str]:
        lines: list[str] = []
        for snapshot in snapshots or []:
            snapshot_type = self._infer_type(snapshot.expr)
            lines.append(
                f"        {snapshot_type} {snapshot.id} = {self._render_expr(snapshot.expr)};"
            )
        return lines

    def _render_action(self, action: Any) -> str | None:
        if isinstance(action, ContractCall):
            actor = self._render_expr(action.actor)
            args = ", ".join(self._render_expr(arg) for arg in action.args)
            return f"        vm.prank({actor});\n        {self.target_var}.{action.function}({args});"
        return None

    def _split_expectations(self, expectations: list[Any]) -> tuple[list[str], list[str]]:
        pre_action_lines: list[str] = []
        post_action_lines: list[str] = []
        for expectation in expectations or []:
            if isinstance(expectation, ExpectRevert):
                pre_action_lines.append("        vm.expectRevert();")
            elif isinstance(expectation, ExpectEmit):
                pre_action_lines.append("        vm.expectEmit(true, true, true, true);")
                pre_action_lines.append(f"        // expected event: {expectation.event_name}")
            elif isinstance(expectation, AssertEq):
                post_action_lines.append(
                    f"        assertEq({self._render_expr(expectation.left)}, {self._render_expr(expectation.right)});"
                )
            elif isinstance(expectation, AssertTrue):
                post_action_lines.append(f"        assertTrue({self._render_expr(expectation.expr)});")
            else:
                post_action_lines.append(f"        // unsupported expectation: {expectation}")
        return pre_action_lines, post_action_lines

    def _render_expr(self, expr: Any) -> str:
        if isinstance(expr, Actor):
            return expr.name
        if isinstance(expr, Sender):
            return "sender"
        if isinstance(expr, Value):
            return "msg.value"
        if isinstance(expr, Balance):
            return "address(this).balance"
        if isinstance(expr, TxOrigin):
            return "tx.origin"
        if isinstance(expr, BlockNumber):
            return "block.number"
        if isinstance(expr, Timestamp):
            return "block.timestamp"
        if isinstance(expr, ParamRef):
            return expr.name
        if isinstance(expr, VarRef):
            return expr.name
        if isinstance(expr, SnapshotRef):
            return expr.id
        if isinstance(expr, ResultRef):
            return "result"
        if isinstance(expr, IntConst):
            return str(expr.value)
        if isinstance(expr, BoolConst):
            return "true" if expr.value else "false"
        if isinstance(expr, StringConst):
            return f'"{expr.value}"'
        if isinstance(expr, HexConst):
            return expr.value
        if isinstance(expr, TypeCast):
            return f"{expr.type_name}({self._render_expr(expr.expr)})"
        if isinstance(expr, GetterCall):
            args = ", ".join(self._render_expr(arg) for arg in expr.args)
            return f"{self.target_var}.{expr.field}({args})"
        if isinstance(expr, StorageRead):
            args = ", ".join(self._render_expr(arg) for arg in expr.args)
            return f"{self.target_var}.{expr.field}({args})"
        if isinstance(expr, GenericCall):
            args = ", ".join(self._render_expr(arg) for arg in expr.args)
            return f"{expr.callee}({args})"
        if isinstance(expr, MemberAccess):
            return f"{self._render_expr(expr.base)}.{expr.member}"
        if isinstance(expr, UnOp):
            if expr.op == UnaryOp.NOT:
                return f"!({self._render_expr(expr.expr)})"
            if expr.op == UnaryOp.NEG:
                return f"-({self._render_expr(expr.expr)})"
            if expr.op == UnaryOp.BITNOT:
                return f"~({self._render_expr(expr.expr)})"
            return f"{expr.op.value}({self._render_expr(expr.expr)})"
        if isinstance(expr, BinOp):
            return self._render_binop(expr)
        return str(expr)

    def _render_binop(self, expr: BinOp) -> str:
        if expr.op == BinaryOp.IMPLIES:
            return f"(!({self._render_expr(expr.left)}) || ({self._render_expr(expr.right)}))"
        op = expr.op.value if hasattr(expr.op, "value") else str(expr.op)
        return f"({self._render_expr(expr.left)}) {op} ({self._render_expr(expr.right)})"

    def _infer_type(self, expr: Any) -> str:
        if isinstance(expr, BoolConst):
            return "bool"
        if isinstance(expr, (Sender, Value, Balance, TxOrigin, BlockNumber, Timestamp, IntConst, BinOp, UnOp, GetterCall, StorageRead, GenericCall, SnapshotRef)):
            if self._is_boolish(expr):
                return "bool"
            return "uint256"
        if isinstance(expr, (ParamRef, VarRef)):
            return "uint256"
        return "uint256"

    def _is_boolish(self, expr: Any) -> bool:
        if isinstance(expr, BoolConst):
            return True
        if isinstance(expr, UnOp) and expr.op == UnaryOp.NOT:
            return True
        if isinstance(expr, BinOp) and expr.op in {BinaryOp.EQ, BinaryOp.NEQ, BinaryOp.LT, BinaryOp.GT, BinaryOp.LEQ, BinaryOp.GEQ, BinaryOp.AND, BinaryOp.OR, BinaryOp.IMPLIES}:
            return True
        return False
