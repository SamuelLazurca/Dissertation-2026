from spec_extractor import ContractSpec, SpecExtractor
from spec_parser import SpecParser
from ast_classes import *


class TestGenerator:
    def __init__(self, contract_spec: ContractSpec):
        self.contract_spec = contract_spec
        self.ctx = {
            "contract_fields": contract_spec.fields
        }

        self.spec_parser = SpecParser('grammar.lark')

        self.for_fuzzing = False

    def expr_to_var_name(self, expr):
        s = expr.to_solidity()
        s = s.replace("msg.sender", "msg_sender")
        s = s.replace("[", "_").replace("]", "")
        s = s.replace("(", "_").replace(")", "")
        s = s.replace(".", "_")
        return f"old_{s}"

    def generate_old_snapshots(self, expr):
        olds = expr.collect_old()
        lines: list[str] = []

        for o in olds:
            var_name = self.expr_to_var_name(o)
            solidity_expr = o.to_solidity()
            base_name = solidity_expr.split("(", 1)[0].split(".", 1)[0]

            def _read_type(obj):
                for attr in ("param_type", "field_type", "var_type", "type", "sol_type"):
                    t = getattr(obj, attr, None)
                    if t:
                        return t
                return None
            
            def _extract_mapping_value_type(mapping_type):
                """Extract value type from mapping(keyType => valueType)"""
                if not mapping_type or "=>" not in mapping_type:
                    return None
                # Get the part after =>
                parts = mapping_type.split("=>")
                if len(parts) >= 2:
                    # Extract the value type, strip whitespace
                    value_type = parts[1].strip().rstrip(")")
                    return value_type
                return None

            var_type = None
            if solidity_expr == "msg.sender":
                var_type = "address"
            elif isinstance(o, Int):
                var_type = "uint"
            elif isinstance(o, Bool):
                var_type = "bool"
            else:
                for f in getattr(self.contract_spec, "fields", []):
                    field_name = getattr(f, "field_name", getattr(f, "name", None))
                    if field_name == base_name:
                        var_type = _read_type(f)
                        if var_type and "mapping" in var_type and "(" in solidity_expr:
                            value_type = _extract_mapping_value_type(var_type)
                            if value_type:
                                var_type = value_type
                        break

                if var_type is None:
                    for spec_block in getattr(self.contract_spec, "specs", []):
                        for p in getattr(spec_block, "params", []):
                            param_name = getattr(p, "param_name", getattr(p, "name", None))
                            if param_name == base_name:
                                var_type = _read_type(p)
                                # If it's a mapping and we're accessing it with a key, get the value type
                                if var_type and "mapping" in var_type and "[" in solidity_expr:
                                    value_type = _extract_mapping_value_type(var_type)
                                    if value_type:
                                        var_type = value_type
                                break
                        if var_type is not None:
                            break

            var_type = var_type or "var"
            lines.append(f"        {var_type} {var_name} = {o.to_solidity(self.ctx)};")

        return lines

    def classify(expr):
        if isinstance(expr, Mapping):
            return "state_local"   # ex: balanceOf[x]
        if isinstance(expr, Var):
            return "input"         # parametru
        if isinstance(expr, Int):
            return "const"
        if hasattr(expr, "left") and hasattr(expr, "right"):
            l = classify(expr.left)
            r = classify(expr.right)
            if "state" in (l, r):
                return "mixed"
            return "input"
        return "unknown"

    def lower_requires(self, expr):
        setup = []
        assumes = []

        # --- AND ---
        if isinstance(expr, And):
            s1, a1 = self.lower_requires(expr.left)
            s2, a2 = self.lower_requires(expr.right)
            return s1 + s2, a1 + a2

        # --- input > const ---
        if isinstance(expr, Gt):
            if isinstance(expr.left, Var) and isinstance(expr.right, Int):
                var = expr.left.to_solidity(self.ctx)
                c = expr.right.value

                setup.append(
                    f"{var} = bound({var}, {c+1}, type(uint256).max-1);"
                )
                return setup, assumes

        # --- input >= const ---
        if isinstance(expr, Ge):
            if isinstance(expr.left, Var) and isinstance(expr.right, Int):
                var = expr.left.to_solidity(self.ctx)
                c = expr.right.value

                setup.append(
                    f"{var} = bound({var}, {c}, type(uint256).max-1);"
                )
                return setup, assumes

        # --- input <= expr ---
        if isinstance(expr, Le):
            if isinstance(expr.left, Var):
                var = expr.left.to_solidity(self.ctx)
                rhs = expr.right.to_solidity(self.ctx)

                setup.append(
                    f"{var} = bound({var}, 0, {rhs});"
                )
                return setup, assumes

        # --- mapping >= input ---
        if isinstance(expr, Ge):
            if isinstance(expr.left, Mapping) and isinstance(expr.right, Var):
                mapping_expr = expr.left
                var = expr.right.to_solidity(self.ctx)

                # extrage index (ex: msg.sender)
                index = mapping_expr.index.to_solidity(self.ctx)
                base = mapping_expr.base.to_solidity(self.ctx)

                setup.append(f"{var} = bound({var}, 1, type(uint256).max)-1;")

                setup.append(
                    f"uint256 __bal_{var} = {var} + 1;"
                )

                setup.append(
                    f"deal(address(c), address(this), __bal_{var});"
                )

                return setup, assumes

        # --- input != something ---
        if isinstance(expr, Neq):
            assumes.append(f"vm.assume{expr.to_solidity(self.ctx)};")
            return setup, assumes

            # --- fallback ---
            assumes.append(f"vm.assume{expr.to_solidity(self.ctx)};")
            return setup, assumes

    def generate_tests(self, output_file_path=None):
        test_contract_code = f"// SPDX-License-Identifier: UNLICENSED\n"
        test_contract_code += f"pragma solidity ^0.8.0;\n\n"
        test_contract_code += f"import \"forge-std/Test.sol\";\n"
        test_contract_code += f"import \"../input/{self.contract_spec.contract_name}.sol\";\n\n"
        test_contract_code += f"contract {self.contract_spec.contract_name}Test is Test {{\n"
        test_contract_code += "    // This is a generated test contract. It may require manual adjustments.\n\n"
        test_contract_code += f"    {self.contract_spec.contract_name} c;\n\n"
        test_contract_code += "    function setUp() public {\n"
        test_contract_code += f"        c = new {self.contract_spec.contract_name}();\n"
        test_contract_code += "    }\n\n"

        for block in self.contract_spec.specs:
            test_code = f"    // Test for {block.func_name}({', '.join([f'{param.param_type} {param.param_name}' for param in block.params])})\n"
            test_code += f"    function test_{block.func_name}({', '.join([f"{param.param_type} {param.param_name}" for param in block.params])}) public {{\n"
            setup_lines: list[str] = []
            old_lines: set[str] = set()
            assume_lines: set[str] = set()
            assert_lines: set[str] = set()
            seen_bounds = set()

            for s in block.specs:
                expr = self.spec_parser.parse(s)
                olds = expr.collect_old()
                seen = set()
                mapping = {}

                for o in olds:
                    key = o.to_solidity()
                    if key not in seen:
                        seen.add(key)
                    else:
                        continue
                    mapping[key] = self.expr_to_var_name(o)

                new_expr = expr.replace_old(mapping)
                snapshot_lines = self.generate_old_snapshots(expr)

                assert_line = f"        {new_expr.to_solidity(self.ctx)}"

                if isinstance(expr, Requires):

                    if self.for_fuzzing:
                        setup, assumes = self.lower_requires(expr.expr)
                        
                        for s in setup:
                            var_name = s.split(" ")[0]
                            if var_name not in seen_bounds:
                                seen_bounds.add(var_name)
                                setup_lines.append(f"        {s}")
                        for a in assumes:
                            assume_lines.add(f"        {a}")
                    else:
                        assume_lines.add(f"        vm.assume{expr.expr.to_solidity(self.ctx)};")
                elif isinstance(expr, Ensures):
                    assert_lines.add(assert_line)

                old_lines.update(set(snapshot_lines))
            
            setup_part = "\n".join(setup_lines) + "\n" if setup_lines else ""
            old_part = "\n".join(old_lines) + "\n" if old_lines else ""
            assume_part = "\n".join(assume_lines) + "\n" if assume_lines else ""
            assert_part = "\n".join(assert_lines) + "\n" if assert_lines else ""
            function_call = f"        c.{block.func_name}({', '.join([param.param_name for param in block.params])});\n"
            test_code += f"{setup_part}\n{assume_part}\n{old_part}\n{function_call}\n{assert_part}    }}\n"

            test_contract_code += test_code + "\n"

        test_contract_code += "}\n"

        if output_file_path:
            with open(output_file_path, 'w', encoding='utf-8') as f:
                f.write(test_contract_code)
        else:
            print(test_contract_code)
        
