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

        
        