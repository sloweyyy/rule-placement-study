from pathlib import Path

import pytest

from rule_placement.config import load_study

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def study():
    return load_study(ROOT / "study.toml")
