from pathlib import Path

import pytest

from main import GRAMMAR_PATH
from spec_parser import SpecParser

GOLDEN_DIR = Path(__file__).resolve().parent / "golden"


def pytest_addoption(parser):
    parser.addoption(
        "--update-golden",
        action="store_true",
        default=False,
        help="Rewrite tests/golden/*.t.sol from the current generator output instead of comparing.",
    )


@pytest.fixture(scope="session")
def spec_parser() -> SpecParser:
    # Compiling the Lark grammar is slow; build it once for the whole test session.
    return SpecParser(GRAMMAR_PATH)


@pytest.fixture(scope="session")
def update_golden(request) -> bool:
    return request.config.getoption("--update-golden")


@pytest.fixture(scope="session")
def golden_dir() -> Path:
    return GOLDEN_DIR
