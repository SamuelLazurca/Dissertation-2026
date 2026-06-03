from dataclasses import dataclass, field
from typing import Any, List
from enum import Enum

@dataclass(frozen=True)
class Sender:
    pass

@dataclass(frozen=True)
class Value:
    pass

@dataclass(frozen=True)
class Balance:
    pass

@dataclass(frozen=True)
class TxOrigin:
    pass

@dataclass(frozen=True)
class BlockNumber:
    pass

@dataclass(frozen=True)
class Timestamp:
    pass

@dataclass(frozen=True)
class ParamRef:
    name: str

@dataclass(frozen=True)
class ResultRef:
    pass

@dataclass(frozen=True)
class TypeCast:
    type_name: str
    expr: Any

@dataclass(frozen=True)
class IntConst:
    value: int

@dataclass(frozen=True)
class BoolConst:
    value: bool

@dataclass(frozen=True)
class StringConst:
    value: str

@dataclass(frozen=True)
class HexConst:
    value: str

@dataclass(frozen=True)
class VarRef:
    name: str

@dataclass(frozen=True)
class GetterCall:
    contract: str
    field: str
    args: tuple = ()

@dataclass(frozen=True)
class GenericCall:
    callee: str
    args: tuple = ()

@dataclass(frozen=True)
class StorageRead:
    contract: str
    field: str
    args: tuple = ()

@dataclass(frozen=True)
class MemberAccess:
    base: Any
    member: str

@dataclass(frozen=True)
class BinOp:
    op: str
    left: Any
    right: Any

@dataclass(frozen=True)
class UnOp:
    op: str
    expr: Any

@dataclass(frozen=True)
class SnapshotRef:
    id: str

@dataclass(frozen=True)
class Snapshot:
    id: str
    expr: Any

@dataclass(frozen=True)
class RequiresStmt:
    expr: Any

@dataclass(frozen=True)
class EnsuresStmt:
    expr: Any

@dataclass(frozen=True)
class InvariantStmt:
    expr: Any

@dataclass(frozen=True)
class RevertsIfStmt:
    expr: Any

@dataclass(frozen=True)
class ModifiesStmt:
    locations: tuple

@dataclass(frozen=True)
class UnchangedStmt:
    locations: tuple

@dataclass
class FunctionRef:
    contract_name: str
    function_name: str
    params: list
    statements: list = field(default_factory=list)
    snapshots: list = field(default_factory=list)

class BinaryOp(Enum):
    ADD = "+"
    SUB = "-"
    MUL = "*"
    DIV = "/"
    MOD = "%"
    EXP = "**"
    EQ = "=="
    NEQ = "!="
    LT = "<"
    GT = ">"
    LEQ = "<="
    GEQ = ">="
    AND = "&&"
    OR = "||"
    BITAND = "&"
    BITOR = "|"
    XOR = "^"
    SHL = "<<"
    SHR = ">>"
    IMPLIES = "==>"  

class UnaryOp(Enum):
    NOT = "!"
    NEG = "-"
    BITNOT = "~"
