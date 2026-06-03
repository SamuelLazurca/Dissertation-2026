from lark import Transformer, v_args
from ast_classes import *

@v_args(inline=True)
class ASTBuilder(Transformer):
    @staticmethod
    def _is_token(value):
        return hasattr(value, "type")

    def _as_expr(self, value):
        return Var(str(value)) if self._is_token(value) else value

    def _callee_name(self, callee):
        if isinstance(callee, Var):
            return callee.name
        if isinstance(callee, Member):
            return f"{self._callee_name(callee.base)}.{callee.member}"
        if isinstance(callee, Index):
            return f"{self._callee_name(callee.base)}[{callee.index}]"
        return str(callee)

    # --- literals ---
    def int(self, value):
        return Int(int(value))

    def true(self, _):
        return Bool(True)

    def false(self, _):
        return Bool(False)

    # --- variables ---
    def var(self, name):
        return Var(str(name))

    # --- arithmetic / bitwise / logic ---
    def add(self, left, _op, right):
        return Add(left, right)

    def sub(self, left, _op, right):
        return Sub(left, right)

    def mul(self, left, _op, right):
        return Mul(left, right)

    def div(self, left, _op, right):
        return Div(left, right)

    def mod(self, left, _op, right):
        return Mod(left, right)

    def exp(self, left, _op, right):
        return Exp(left, right)

    def neg(self, _op, expr):
        return Neg(expr)

    def bit_not(self, _op, expr):
        return BitNot(expr)

    def lshift(self, left, _op, right):
        return LShift(left, right)

    def rshift(self, left, _op, right):
        return RShift(left, right)

    def bit_and(self, left, _op, right):
        return AndBit(left, right)

    def bit_or(self, left, _op, right):
        return OrBit(left, right)

    def bit_xor(self, left, _op, right):
        return XorBit(left, right)

    def eq(self, left, _op, right):
        return Eq(left, right)

    def neq(self, left, _op, right):
        return Neq(left, right)

    def gt(self, left, _op, right):
        return Gt(left, right)

    def lt(self, left, _op, right):
        return Lt(left, right)

    def ge(self, left, _op, right):
        return Ge(left, right)

    def le(self, left, _op, right):
        return Le(left, right)

    def and_(self, left, _op, right):
        return And(left, right)

    def or_(self, left, _op, right):
        return Or(left, right)

    def impl(self, left, _op, right):
        return Impl(left, right)

    def not_(self, _op, expr):
        return Not(expr)

    # --- old ---
    def old(self, _kw, _lpar, expr, _rpar):
        return Old(expr)

    # --- statements ---
    def invariant(self, _kw, expr, _semi):
        return Invariant(expr)

    def ensures(self, _kw, expr, _semi):
        return Ensures(expr)

    def requires(self, _kw, expr, _semi):
        return Requires(expr)

    def start(self, spec):
        return spec

    def spec(self, stmts):
        return stmts

    def parens(self, _lpar, expr, _rpar):
        return expr

    def modifies(self, _kw, locations, _semi):
        return Modifies(locations)

    def unchanged(self, _kw, locations, _semi):
        return Unchanged(locations)

    def reverts_if(self, _kw, _if, expr, _semi):
        return RevertsIf(expr)

    # --- locations ---
    def location_list(self, first, *rest):
        locations = [self._as_expr(first)]
        for item in rest:
            if not self._is_token(item):
                locations.append(self._as_expr(item))
        return locations

    def location(self, *parts):
        if len(parts) == 1:
            return self._as_expr(parts[0])
        if len(parts) == 3:
            base, _dot, name = parts
            return Member(self._as_expr(base), str(name))
        if len(parts) == 4:
            base, _lbrack, index, _rbrack = parts
            return Index(self._as_expr(base), index)
        return self._as_expr(parts[0])

    # --- postfix suffixes ---
    def member(self, _dot, name):
        member_name = str(name)
        return lambda base: Member(base, member_name)

    def index(self, _lbrack, index_expr, _rbrack):
        return lambda base: Index(base, index_expr)

    def funcall(self, _lpar, *rest):
        args = [item for item in rest if not self._is_token(item)]

        def apply(base):
            return FuncCall(self._callee_name(base), args)

        return apply

    def result(self, _):
        return Result()

    def hex(self, value):
        return HexNumber(str(value))

    def string(self, value):
        return String(str(value))

    def postfix(self, base, *rest):
        expr = base
        for suffix in rest:
            if callable(suffix):
                expr = suffix(expr)
        return expr