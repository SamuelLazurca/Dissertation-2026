from dataclasses import dataclass
from typing import Any

from semantic_classes import *
from test_classes import *


@dataclass(frozen=True)
class ActionPlan:
    actor: Actor
    contract: str
    function: str
    args: tuple


class ActionSynthesizer:
    def _param_name(self, param: Any) -> str:
        return getattr(param, "param_name", getattr(param, "name", str(param)))

    def _default_actor(self, objective: FunctionObjective) -> Actor:
        return Actor("sender")

    def synthesize(self, objective: FunctionObjective) -> ContractCall:
        actor = self._default_actor(objective)
        args = tuple(ParamRef(self._param_name(param)) for param in objective.param_names)
        return ContractCall(
            actor=actor,
            contract=objective.contract_name,
            function=objective.function,
            args=args,
        )
