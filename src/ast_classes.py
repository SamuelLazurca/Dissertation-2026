from dataclasses import dataclass

# --- Expressions ---

@dataclass
class Int:
    value: int

@dataclass
class Var:
    name: str

@dataclass
class Bool:
    value: bool

@dataclass
class Result:
    pass

@dataclass
class HexNumber:
    value: str

@dataclass
class String:
    value: str

@dataclass
class Parens:
    expr: any

@dataclass
class Neg:
    expr: any

@dataclass
class BitNot:
    expr: any

@dataclass
class Exp:
    left: any
    right: any

@dataclass
class Not:
    expr: any

@dataclass
class LShift:
    left: any
    right: any

@dataclass
class RShift:
    left: any
    right: any

@dataclass
class And:
    left: any
    right: any

@dataclass
class Or:
    left: any
    right: any

@dataclass
class Xor:
    left: any
    right: any

@dataclass
class AndBit:
    left: any
    right: any

@dataclass
class OrBit:
    left: any
    right: any

@dataclass
class XorBit:
    left: any
    right: any

@dataclass
class Eq:
    left: any
    right: any

@dataclass
class Neq:
    left: any
    right: any

@dataclass
class Gt:
    left: any
    right: any

@dataclass
class Lt:
    left: any
    right: any

@dataclass
class Ge:
    left: any
    right: any

@dataclass
class Le:
    left: any
    right: any

@dataclass
class Impl:
    left: any
    right: any

@dataclass
class Add:
    left: any
    right: any

@dataclass
class Sub:
    left: any
    right: any

@dataclass
class Mul:
    left: any
    right: any

@dataclass
class Div:
    left: any
    right: any

@dataclass
class Mod:
    left: any
    right: any

@dataclass
class Old:
    expr: any

@dataclass
class Index:
    base: any
    index: any

@dataclass
class Member:
    base: any
    member: str

@dataclass
class FuncCall:
    callee: str
    args: list

# --- Statements ---

@dataclass
class Invariant:
    expr: any

@dataclass
class Ensures:
    expr: any

@dataclass
class Requires:
    expr: any

@dataclass
class Modifies:
    locations: list

@dataclass
class Unchanged:
    locations: list

@dataclass
class RevertsIf:
    expr: any
