from semantic_classes import *
from test_classes import *
    

class ObjectiveMapper: 

    def _negate(self, expr: Any):
        if isinstance(expr, BinOp):
            if expr.op == BinaryOp.AND:
                return BinOp(BinaryOp.OR, self._negate(expr.left), self._negate(expr.right))
            if expr.op == BinaryOp.OR:
                return BinOp(BinaryOp.AND, self._negate(expr.left), self._negate(expr.right))
            if expr.op == BinaryOp.IMPLIES:
                return BinOp(BinaryOp.AND, expr.left, self._negate(expr.right))
            if expr.op == BinaryOp.EQ:
                return BinOp(BinaryOp.NEQ, expr.left, expr.right)
            if expr.op == BinaryOp.NEQ:
                return BinOp(BinaryOp.EQ, expr.left, expr.right)
            if expr.op == BinaryOp.GEQ:
                return BinOp(BinaryOp.LT, expr.left, expr.right)
            if expr.op == BinaryOp.LEQ:
                return BinOp(BinaryOp.GT, expr.left, expr.right)
            if expr.op == BinaryOp.GT:
                return BinOp(BinaryOp.LEQ, expr.left, expr.right)
            if expr.op == BinaryOp.LT:
                return BinOp(BinaryOp.GEQ, expr.left, expr.right)
            return UnOp(UnaryOp.NOT, expr)

        if isinstance(expr, UnOp):
            if expr.op == UnaryOp.NOT:
                return expr.expr  
            return UnOp(UnaryOp.NOT, expr)
        
        raise NotImplementedError(f"Unsupported expression type for negation: {type(expr)}")

    def _map_success(self, function: FunctionRef) -> SuccessObjective:
        requires = [stmt.expr for stmt in function.statements if isinstance(stmt, RequiresStmt)]
        ensures = [stmt.expr for stmt in function.statements if isinstance(stmt, EnsuresStmt)]

        return SuccessObjective(
            requirements=requires,
            expectations=ensures,
        )

    def _map_negative(self, function: FunctionRef) -> list[RevertObjective]:
        requires = [stmt.expr for stmt in function.statements if isinstance(stmt, RequiresStmt)]

        objectives = []

        for req in requires:
            objectives.append(
                RevertObjective(
                    violated_requirement=req,
                    preserved_requirements=[r for r in requires if r != req],
                    violated_condition=self._negate(req)
                )
            )

        return objectives

    def map_function(self, function: FunctionRef) -> FunctionObjective:
        success_objective = self._map_success(function)
        negative_objectives = self._map_negative(function)

        return FunctionObjective(
            contract_name=function.contract_name,
            function=function.function_name,
            snapshots=function.snapshots,
            param_names=function.params,
            success_objective=success_objective,
            negative_objectives=negative_objectives
        )

