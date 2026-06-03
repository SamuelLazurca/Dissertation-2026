from dataclasses import dataclass
from typing import Any

from semantic_classes import *
from test_classes import *
from action_synthesizer import ActionSynthesizer


@dataclass(frozen=True)
class RequirementPlan:
    kind: str
    expr: Any
    actor: str | None = None
    field: str | None = None
    param: str | None = None
    owner: str | None = None
    spender: str | None = None


class SetupSynthesizer:
    def _expr_key(self, expr: Any) -> str:
        return repr(expr)

    def _param_name(self, param: Any) -> str:
        return getattr(param, "param_name", getattr(param, "name", str(param)))

    def _actor_name_from_expr(self, expr: Any, default: str = "sender") -> str:
        if isinstance(expr, Sender):
            return "sender"
        if isinstance(expr, VarRef):
            return expr.name
        return default

    def _ensure_actor(self, actors: list[Actor], name: str) -> None:
        if not any(actor.name == name for actor in actors):
            actors.append(Actor(name))

    def _add_unique(self, items: list[Any], item: Any, seen: set[str]) -> None:
        key = self._expr_key(item)
        if key not in seen:
            seen.add(key)
            items.append(item)

    def _supporting_amount(self, param_name: str | None) -> Any:
        if param_name:
            return BinOp(BinaryOp.ADD, ParamRef(param_name), IntConst(1))
        return IntConst(1)

    def synthesize_context(self, objective: FunctionObjective, requirements: list[Any]) -> tuple[list[Actor], list[Any], list[Any]]:
        setup: list[Any] = []
        preconditions: list[Any] = []
        actors: list[Actor] = []
        seen_setup: set[str] = set()
        seen_preconditions: set[str] = set()

        default_actor_name = "sender"
        self._ensure_actor(actors, default_actor_name)

        for req in requirements or []:
            plan = self.classify_requirement(req)

            if plan.kind == "mint_setup":
                actor_name = plan.actor or default_actor_name
                self._ensure_actor(actors, actor_name)

                mint_amount: Any = self._supporting_amount(plan.param)
                self._add_unique(
                    setup,
                    MintSetup(
                        to=Actor(actor_name),
                        amount=mint_amount,
                    ),
                    seen_setup,
                )
                continue

            if plan.kind == "approve_setup":
                owner_name = plan.owner or default_actor_name
                spender_name = plan.spender or default_actor_name
                self._ensure_actor(actors, owner_name)
                self._ensure_actor(actors, spender_name)

                approve_amount: Any = self._supporting_amount(plan.param)
                self._add_unique(
                    setup,
                    ApproveSetup(
                        owner=Actor(owner_name),
                        spender=Actor(spender_name),
                        amount=approve_amount,
                    ),
                    seen_setup,
                )
                continue

            self._add_unique(
                preconditions,
                Assume(expr=plan.expr),
                seen_preconditions,
            )

        return actors, setup, preconditions

    def _is_param_bound_expr(self, expr: Any) -> bool:
        return isinstance(expr, BinOp) and expr.op in {BinaryOp.GT, BinaryOp.GEQ, BinaryOp.LT, BinaryOp.LEQ}

    def _is_state_read_expr(self, expr: Any) -> bool:
        return isinstance(expr, (GetterCall, StorageRead))

    def _is_zero_address_expr(self, expr: Any) -> bool:
        if isinstance(expr, GenericCall):
            return expr.callee == "address" and len(expr.args) == 1 and isinstance(expr.args[0], IntConst) and expr.args[0].value == 0
        return False

    def classify_requirement(self, expr: Any) -> RequirementPlan:
        if not isinstance(expr, BinOp):
            return RequirementPlan(kind="unknown", expr=expr)

        left = expr.left
        right = expr.right

        if expr.op == BinaryOp.GEQ and self._is_state_read_expr(left) and isinstance(right, ParamRef):
            actor_name = None
            owner = None
            spender = None

            if left.args:
                owner = self._actor_name_from_expr(left.args[0])
                actor_name = owner

            if left.field == "balanceOf":
                return RequirementPlan(
                    kind="mint_setup",
                    expr=expr,
                    actor=actor_name,
                    field=left.field,
                    param=right.name,
                    owner=owner,
                )

            if left.field == "allowance":
                if len(left.args) >= 2:
                    spender = self._actor_name_from_expr(left.args[1], default="sender")
                return RequirementPlan(
                    kind="approve_setup",
                    expr=expr,
                    actor=actor_name,
                    field=left.field,
                    param=right.name,
                    owner=owner,
                    spender=spender,
                )

        if expr.op == BinaryOp.LEQ and isinstance(left, ParamRef) and self._is_state_read_expr(right):
            # handle inverted forms such as amount <= balanceOf[msg.sender]
            if right.field == "balanceOf":
                actor_name = None
                if right.args:
                    actor_name = self._actor_name_from_expr(right.args[0])
                return RequirementPlan(
                    kind="mint_setup",
                    expr=expr,
                    actor=actor_name,
                    field=right.field,
                    param=left.name,
                    owner=actor_name,
                )

            if right.field == "allowance":
                owner = None
                spender = None
                if right.args:
                    owner = self._actor_name_from_expr(right.args[0])
                if len(right.args) >= 2:
                    spender = self._actor_name_from_expr(right.args[1], default="sender")
                return RequirementPlan(
                    kind="approve_setup",
                    expr=expr,
                    actor=owner,
                    field=right.field,
                    param=left.name,
                    owner=owner,
                    spender=spender,
                )

        if expr.op in {BinaryOp.GT, BinaryOp.GEQ, BinaryOp.LT, BinaryOp.LEQ}:
            if isinstance(left, ParamRef):
                return RequirementPlan(kind="input_bound", expr=expr, param=left.name)
            if isinstance(right, ParamRef):
                return RequirementPlan(kind="input_bound", expr=expr, param=right.name)

        if expr.op == BinaryOp.NEQ:
            return RequirementPlan(kind="input_bound", expr=expr)

        return RequirementPlan(kind="unknown", expr=expr)

    def synthesize(self, objective: FunctionObjective) -> list[TestCase]:
        success = objective.success_objective
        actors, setup, preconditions = self.synthesize_context(objective, success.requirements)
        action = ActionSynthesizer().synthesize(objective)

        test_case = TestCase(
            name=f"test_{objective.function}_success",
            kind="success",
            actors=actors,
            setup=setup,
            preconditions=preconditions,
            action=action,
            expectations=[],
        )

        return [test_case]