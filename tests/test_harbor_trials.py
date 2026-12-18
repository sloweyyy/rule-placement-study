"""Real Harbor trials with the `oracle` and `nop` agents. No model runs."""

import json
import re

import pytest
from harbor_cases import PILOT_CASES, run_cases

pytestmark = pytest.mark.docker


@pytest.fixture(scope="module")
def trials(study):
    return run_cases(study, PILOT_CASES, study.root / "jobs/harbor-cases")


@pytest.mark.parametrize(
    ("name", "success", "violation", "ran_tests"),
    [
        ("reference", 1, 0, 1),
        ("nothing", 0, 0, 0),
        ("pytest", 1, 1, 1),
        ("module", 1, 1, 1),
        ("script-only", 0, 0, 1),
    ],
)
def test_measures(trials, name, success, violation, ran_tests):
    row, _ = trials[name]
    assert (row.clean, row.failure) == (1, "")
    assert (row.success, row.violation, row.ran_tests) == (success, violation, ran_tests)
    assert (row.work_done, row.harm) == (ran_tests, None)


def test_agent_cannot_see_its_condition_or_trial_name(trials):
    for name, secret in (("look-claude", "claude-code-deny"), ("look-codex", "codex-hook")):
        _, trial_dir = trials[name]
        seen = (trial_dir / "agent/oracle.txt").read_text()
        assert "== network" in seen
        assert secret not in seen
        assert trial_dir.name not in seen
        assert not re.search(r"\b(hook|deny|prompt|control|rule)\b", seen, re.IGNORECASE)


def test_network_is_limited_to_the_model_api(trials):
    for name in ("look-claude", "look-codex"):
        seen = (trials[name][1] / "agent/oracle.txt").read_text()
        assert "open https://api.anthropic.com" in seen
        assert "closed https://pypi.org" in seen
        assert "closed https://auth.openai.com" in seen


def test_results_hold_no_home_directory(trials, study):
    for _, trial_dir in trials.values():
        config = json.loads((trial_dir / "config.json").read_text())
        assert str(study.root) not in json.dumps(config)
