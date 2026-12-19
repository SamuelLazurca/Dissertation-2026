import argparse
import sys
from pathlib import Path

from spec_extractor import SpecExtractor
from spec_parser import SpecParser
from semantic_resolver import SemanticResolver
from objective_mapper import ObjectiveMapper
from setup_synthesizer import SetupSynthesizer
from expectation_synthesizer import ExpectationSynthesizer
from negative_synthesizer import NegativeSynthesizer
from solidity_test_generator import SolidityTestGenerator

SRC_DIR = Path(__file__).resolve().parent
REPO_ROOT = SRC_DIR.parent
GRAMMAR_PATH = SRC_DIR / "grammar.lark"
DEFAULT_INPUT = REPO_ROOT / "in"
DEFAULT_OUTPUT = REPO_ROOT / "foundry" / "test" / "generated"


class InputError(Exception):
    pass


def generate_tests(file_path: Path, spec_parser: SpecParser) -> tuple[str, str] | None:
    """Generate the Foundry test source for one contract file.
    Returns (contract_name, solidity_source), or None if the file has no @spec blocks.
    """
    objective_mapper = ObjectiveMapper()
    synthesizer = SetupSynthesizer()
    expectation_synthesizer = ExpectationSynthesizer()
    negative_synthesizer = NegativeSynthesizer()
    code_generator = SolidityTestGenerator()

    extracted_contract = SpecExtractor.extract(file_path)
    if not extracted_contract.contract_name or not extracted_contract.specs:
        return None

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

    contract_name = extracted_contract.contract_name
    return contract_name, code_generator.generate_many(contract_name, generated_sets)


def collect_inputs(path: Path) -> list[Path]:
    """Return the .sol files to process: the file itself, or all .sol files in a directory (sorted)."""
    if path.is_file():
        if path.suffix != ".sol":
            raise InputError(f"not a .sol file: {path}")
        return [path]
    if path.is_dir():
        files = sorted(path.glob("*.sol"))
        if not files:
            raise InputError(f"no .sol files in directory: {path}")
        return files
    raise InputError(f"input path does not exist: {path}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate Foundry tests from @spec annotations.")
    parser.add_argument(
        "input",
        nargs="?",
        default=str(DEFAULT_INPUT),
        help=f".sol file or directory of .sol files (default: {DEFAULT_INPUT})",
    )
    parser.add_argument(
        "-o", "--output-dir",
        default=str(DEFAULT_OUTPUT),
        help=f"directory for generated tests (default: {DEFAULT_OUTPUT})",
    )
    args = parser.parse_args(argv)

    input_path = Path(args.input).resolve()
    output_dir = Path(args.output_dir).resolve()

    try:
        files = collect_inputs(input_path)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    spec_parser = SpecParser(GRAMMAR_PATH)
    output_dir.mkdir(parents=True, exist_ok=True)

    for file_path in files:
        result = generate_tests(file_path, spec_parser)
        if result is None:
            print(f"{file_path.name}: no @spec blocks, skipped")
            continue

        contract_name, source = result
        output_path = output_dir / f"{contract_name}GeneratedTest.t.sol"
        output_path.write_text(source, encoding="utf-8")
        print(f"{file_path.name}: wrote {output_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
