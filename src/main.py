from spec_extractor import SpecExtractor
from spec_parser import SpecParser
from semantic_resolver import SemanticResolver
from objective_mapper import ObjectiveMapper
from setup_synthesizer import SetupSynthesizer
from expectation_synthesizer import ExpectationSynthesizer
from negative_synthesizer import NegativeSynthesizer
from solidity_test_generator import SolidityTestGenerator

objective_mapper = ObjectiveMapper()
synthesizer = SetupSynthesizer()
expectation_synthesizer = ExpectationSynthesizer()
negative_synthesizer = NegativeSynthesizer()
code_generator = SolidityTestGenerator()

def print_extraction_result(contract):
    print(f"Contract: {contract.contract_name}")
    print("")

    print(f"Fields ({len(contract.fields)}):")
    for field in contract.fields:
        print(
            f"  - {field.name}: type={field.field_type}, "
            f"visibility={field.visibility}, getter={field.has_getter}"
        )
    if not contract.fields:
        print("  (none)")

    print("")
    print(f"Spec blocks ({len(contract.specs)}):")
    for block in contract.specs:
        params = ", ".join(
            f"{param.param_type} {param.param_name}".strip()
            for param in block.params
        )
        print(f"  - {block.func_name}({params})")
        for spec in block.specs:
            print(f"      * {spec}")
    if not contract.specs:
        print("  (none)")

def print_function_ir(function_ir):
    print(f"Function IR: {function_ir.function_name}")
    print("Statements:")
    for stmt in function_ir.statements:
        print(f"  - {stmt}")
    print("Snapshots:")
    for snapshot in function_ir.snapshots:
        print(f"  - {snapshot}")

def print_function_objective(function_objective):
    print(f"Function Objective: {function_objective.function}")
    print("Success Objective:")
    print(f"  Requirements:")
    for req in function_objective.success_objective.requirements:
        print(f"    - {req}")
    print(f"  Expectations:")
    for exp in function_objective.success_objective.expectations:
        print(f"    - {exp}")
    print("Negative Objectives:")
    for neg in function_objective.negative_objectives:
        print(f"  - Violated Requirement: {neg.violated_requirement}")
        print(f"    Preserved Requirements:")
        for pres in neg.preserved_requirements:
            print(f"      - {pres}")
        print(f"    Violated Condition: {neg.violated_condition}")

def print_test_cases(test_cases):
    print("Generated Test Cases:")
    for i, test in enumerate(test_cases, 1):
        print(f"Test Case {test.name}:")
        print(f"  Action: {test.action}")
        for actor in test.actors:
            print(f"  Actor: {actor}")
        for setup in test.setup:
            print(f"  Setup: {setup}")
        for pre in test.preconditions:
            print(f"  Precondition: {pre}")
        for exp in test.expectations:
            print(f"  Expectation: {exp}")
        


if __name__ == "__main__":
    file_path = "../in/MyToken.sol"
    extracted_contract = SpecExtractor.extract(file_path)

    spec_parser = SpecParser("grammar.lark")
    resolver = SemanticResolver(extracted_contract.contract_name, extracted_contract.fields)

    generated_sets: list[tuple] = []

    for block in extracted_contract.specs:
        stmts_ast = [spec_parser.parse(s) for s in block.specs]
        function_ir = resolver.resolve_block(block.func_name, block.params, stmts_ast)

        function_objective = objective_mapper.map_function(function_ir)
        test_cases = synthesizer.synthesize(function_objective)
        for test_case in test_cases:
            test_case.expectations = expectation_synthesizer.synthesize(function_objective)
        test_cases.extend(negative_synthesizer.synthesize(function_objective))
        generated_sets.append((function_objective, test_cases))

    if generated_sets:
        contract_name = generated_sets[0][0].contract_name
        output_path = f"../out/{contract_name}Test.t.sol"
        code_generator.write_many(contract_name, generated_sets, output_path)
        print(f"\nWrote generated Solidity test to {output_path}")

        
        