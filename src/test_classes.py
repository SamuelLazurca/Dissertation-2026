from dataclasses import dataclass, field
from typing import Any, List

@dataclass
class TestSuite:
    contract_name: str
    tests: list
    invariants: list

@dataclass
class TestCase:
    name: str
    kind: str

    actors: list

    setup: list
    preconditions: list

    action: Any

    expectations: list

@dataclass(frozen=True)
class Actor:
    name: str

@dataclass(frozen=True)
class MintSetup:
    to: Any
    amount: Any

@dataclass(frozen=True)
class ApproveSetup:
    owner: Any
    spender: Any
    amount: Any

@dataclass(frozen=True)
class EthBalanceSetup:
    account: Any
    amount: Any

@dataclass(frozen=True)
class ContractCall:
    actor: Any
    contract: str
    function: str
    args: tuple

@dataclass(frozen=True)
class AssertEq:
    left: Any
    right: Any

@dataclass(frozen=True)
class AssertTrue:
    expr: Any

@dataclass(frozen=True)
class ExpectRevert:
    reason: str | None = None

@dataclass(frozen=True)
class ExpectEmit:
    event_name: str
    args: tuple

@dataclass(frozen=True)
class Assume:
    expr: Any

@dataclass(frozen=True)
class SuccessObjective:
    requirements: list
    expectations: list

@dataclass(frozen=True)
class RevertObjective:
    preserved_requirements: list = field(default_factory=list)
    violated_requirement: Any = None
    violated_condition: Any = None

@dataclass(frozen=True)
class FunctionObjective:
    contract_name: str
    function: str
    snapshots: list
    param_names: list
    success_objective: SuccessObjective = None
    negative_objectives: list[RevertObjective] = field(default_factory=list)
