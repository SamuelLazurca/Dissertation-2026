import difflib
from pathlib import Path

import pytest

from main import DEFAULT_INPUT, collect_inputs, generate_tests, main

CONTRACTS = collect_inputs(DEFAULT_INPUT)


@pytest.mark.parametrize("contract_path", CONTRACTS, ids=[p.name for p in CONTRACTS])
def test_golden(contract_path: Path, spec_parser, update_golden: bool, golden_dir: Path):
    result = generate_tests(contract_path, spec_parser)
    if result is None:
        pytest.skip(f"{contract_path.name} has no @spec blocks")

    contract_name, actual = result
    golden_path = golden_dir / f"{contract_name}GeneratedTest.t.sol"

    if update_golden:
        golden_path.parent.mkdir(parents=True, exist_ok=True)
        with open(golden_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(actual)
        pytest.skip(f"golden updated: {golden_path.name}")

    if not golden_path.exists():
        pytest.fail(
            f"missing golden file {golden_path.name}; review the output and run "
            f"`pytest --update-golden` to create it"
        )

    expected = golden_path.read_text(encoding="utf-8")
    if actual != expected:
        diff = "".join(
            difflib.unified_diff(
                expected.splitlines(keepends=True),
                actual.splitlines(keepends=True),
                fromfile=f"golden/{golden_path.name}",
                tofile="actual",
            )
        )
        pytest.fail(
            f"generated output differs from golden {golden_path.name}.\n"
            f"If the change is intended, run `pytest --update-golden` and commit the golden diff.\n\n{diff}",
            pytrace=False,
        )


def test_cli_missing_input_returns_1(capsys):
    assert main(["does_not_exist.sol"]) == 1
    assert "does not exist" in capsys.readouterr().err


def test_cli_single_file_writes_one_test(tmp_path: Path):
    assert main([str(DEFAULT_INPUT / "Vault.sol"), "-o", str(tmp_path)]) == 0
    assert [p.name for p in tmp_path.iterdir()] == ["VaultGeneratedTest.t.sol"]
