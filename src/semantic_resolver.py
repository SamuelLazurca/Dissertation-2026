from dataclasses import dataclass
from ast_classes import *
from semantic_classes import *

@dataclass
class ResolveContext:
    contract_name: str
    field_by_name: dict           
    public_fields: set            
    param_names: set           
    read_mode: str 

class SemanticResolver:
    def __init__(self, contract_name, fields):
        self.contract_name = contract_name
        self.fields = fields
        self.field_by_name = {f.name: f for f in fields}
        self._old_cache = {}   
        self._snapshots = []
        self._counter = 0
        self._snapshot_counter = 0
        self._current_func = None

    def start_function(self, func_name):
        self._old_cache = {}
        self._snapshots = []
        self._counter = 0
        self._current_func = func_name
        self._snapshot_counter = 0

    def finalize_function(self):
        return list(self._snapshots)

    
    def resolve_block(self, function_name: str, params: list, stmts: list):
        self.start_function(function_name)
        param_names = {getattr(p, "param_name", None) for p in params}
        param_names.discard(None)

        ir_statements = []
        for stmt in stmts:
            ir_statements.append(self.resolve_stmt(stmt, param_names))

        return FunctionRef(
            contract_name=self.contract_name,
            function_name=function_name,
            params=params,
            statements=ir_statements,
            snapshots=self.finalize_function(),
        )

    def resolve_stmt(self, stmt: Any, param_names: set):
        if isinstance(stmt, Requires):
            return RequiresStmt(self.resolve_expr(stmt.expr, self._make_ctx(param_names, "oracle")))

        if isinstance(stmt, Ensures):
            return EnsuresStmt(self.resolve_expr(stmt.expr, self._make_ctx(param_names, "oracle")))

        if isinstance(stmt, Invariant):
            return InvariantStmt(self.resolve_expr(stmt.expr, self._make_ctx(param_names, "oracle")))

        if isinstance(stmt, RevertsIf):
            return RevertsIfStmt(self.resolve_expr(stmt.expr, self._make_ctx(param_names, "oracle")))

        if isinstance(stmt, Modifies):
            locations = tuple(self.resolve_expr(loc, self._make_ctx(param_names, "state")) for loc in stmt.locations)
            return ModifiesStmt(locations)

        if isinstance(stmt, Unchanged):
            locations = tuple(self.resolve_expr(loc, self._make_ctx(param_names, "state")) for loc in stmt.locations)
            return UnchangedStmt(locations)


        raise NotImplementedError(f"Unsupported statement type: {type(stmt)}")

    def _make_ctx(self, param_names: set, read_mode: str):
        return ResolveContext(
            contract_name=self.contract_name,
            field_by_name=self.field_by_name,
            public_fields={f.name for f in self.fields if f.visibility == "public"},
            param_names=param_names,
            read_mode=read_mode
        )

    
    def resolve_expr(self, node: Any, ctx: ResolveContext):
        if isinstance(node, Int):
            return IntConst(node.value)
        if isinstance(node, Bool):
            return BoolConst(node.value)
        if isinstance(node, String):
            return StringConst(node.value)
        if isinstance(node, HexNumber):
            return HexConst(node.value)
        if isinstance(node, Result):
            return ResultRef()

        if isinstance(node, Var):
            if node.name in ctx.param_names:
                return ParamRef(node.name)
            return VarRef(node.name)

        if isinstance(node, Member):
            if isinstance(node.base, Var) and node.base.name == "msg" and node.member == "sender":
                return Sender()
            if isinstance(node.base, Var) and node.base.name == "msg" and node.member == "value":
                return Value()
            if isinstance(node.base, Var) and node.base.name == "block" and node.member == "timestamp":
                return Timestamp()
            if isinstance(node.base, Var) and node.base.name == "block" and node.member == "number":
                return BlockNumber()
            if isinstance(node.base, Var) and node.base.name == "tx" and node.member == "origin":
                return TxOrigin()
            if isinstance(node.base, Var) and node.base.name == "this" and node.member == "balance":
                return Balance()

            return MemberAccess(self.resolve_expr(node.base, ctx), node.member)

        if isinstance(node, Index):
            return self._resolve_index(node, ctx)

        if isinstance(node, FuncCall):
            args = tuple(self.resolve_expr(a, ctx) for a in node.args)
            return GenericCall(node.callee, args)
        
        if isinstance(node, Old):
            return self._snapshot_ref(self.resolve_expr(node.expr, self._make_ctx(ctx.param_names, "state")))

        if isinstance(node, Add):
            return BinOp(BinaryOp.ADD, self.resolve_expr(node.left, ctx), self.resolve_expr(node.right, ctx))
        if isinstance(node, Sub):
            return BinOp(BinaryOp.SUB, self.resolve_expr(node.left, ctx), self.resolve_expr(node.right, ctx))
        if isinstance(node, Mul):
            return BinOp(BinaryOp.MUL, self.resolve_expr(node.left, ctx), self.resolve_expr(node.right, ctx))
        if isinstance(node, Div):
            return BinOp(BinaryOp.DIV, self.resolve_expr(node.left, ctx), self.resolve_expr(node.right, ctx))
        if isinstance(node, Mod):
            return BinOp(BinaryOp.MOD, self.resolve_expr(node.left, ctx), self.resolve_expr(node.right, ctx))
        

        if isinstance(node, Neg):
            return UnOp(UnaryOp.NEG, self.resolve_expr(node.expr, ctx))
        if isinstance(node, BitNot):
            return UnOp(UnaryOp.BITNOT, self.resolve_expr(node.expr, ctx))
        if isinstance(node, LShift):
            return BinOp(BinaryOp.SHL, self.resolve_expr(node.left, ctx), self.resolve_expr(node.right, ctx))  
        if isinstance(node, RShift):
            return BinOp(BinaryOp.SHR, self.resolve_expr(node.left, ctx), self.resolve_expr(node.right, ctx))

        if isinstance(node, Exp):
            return BinOp(BinaryOp.EXP, self.resolve_expr(node.left, ctx), self.resolve_expr(node.right, ctx))

        if isinstance(node, Ge):
            return BinOp(BinaryOp.GEQ, self.resolve_expr(node.left, ctx), self.resolve_expr(node.right, ctx))
        if isinstance(node, Le):
            return BinOp(BinaryOp.LEQ, self.resolve_expr(node.left, ctx), self.resolve_expr(node.right, ctx))
        if isinstance(node, Gt):
            return BinOp(BinaryOp.GT, self.resolve_expr(node.left, ctx), self.resolve_expr(node.right, ctx))
        if isinstance(node, Lt):
            return BinOp(BinaryOp.LT, self.resolve_expr(node.left, ctx), self.resolve_expr(node.right, ctx))
        if isinstance(node, Impl):
            return BinOp(BinaryOp.IMPLIES, self.resolve_expr(node.left, ctx), self.resolve_expr(node.right, ctx))
        if isinstance(node, And):
            return BinOp(BinaryOp.AND, self.resolve_expr(node.left, ctx), self.resolve_expr(node.right, ctx))
        if isinstance(node, Or):
            return BinOp(BinaryOp.OR, self.resolve_expr(node.left, ctx), self.resolve_expr(node.right, ctx))
        if isinstance(node, Not):
            return UnOp(UnaryOp.NOT, self.resolve_expr(node.expr, ctx))

        if isinstance(node, Eq):
            return BinOp(BinaryOp.EQ, self.resolve_expr(node.left, ctx), self.resolve_expr(node.right, ctx))
        if isinstance(node, Neq):
            return BinOp(BinaryOp.NEQ, self.resolve_expr(node.left, ctx), self.resolve_expr(node.right, ctx))
        
        
        raise NotImplementedError(f"Unsupported expression type: {type(node)}")

    
    def _flatten_index(self, node: Index):
        args = []
        cur = node
        while isinstance(cur, Index):
            args.append(cur.index)
            cur = cur.base
        args.reverse()
        return cur, args

    def _resolve_index(self, node: Index, ctx: ResolveContext):
        root, arg_nodes = self._flatten_index(node)

        if isinstance(root, Var) and root.name in ctx.field_by_name:
            args = tuple(self.resolve_expr(a, ctx) for a in arg_nodes)
            if ctx.read_mode == "oracle" and root.name in ctx.public_fields:
                return GetterCall(ctx.contract_name, root.name, args)
            return StorageRead(ctx.contract_name, root.name, args)

        # fallback 
        base_ir = self.resolve_expr(root, ctx)
        for a in arg_nodes:
            base_ir = BinOp("[]", base_ir, self.resolve_expr(a, ctx))

        return base_ir

    def _snapshot_ref(self, ir_expr):
        key = repr(ir_expr) 
        if key in self._old_cache:
            return SnapshotRef(self._old_cache[key])

        self._snapshot_counter += 1
        sid = f"old_{self._current_func}_{self._snapshot_counter}"
        self._old_cache[key] = sid
        self._snapshots.append(Snapshot(sid, ir_expr))

        return SnapshotRef(sid)