"""The second pilot and candidate tasks, with all seven conditions and the real agent binaries."""

import pytest
from stub_asserts import assert_commands_are_found, assert_message_is_whole

from rule_placement.stub.check import problems, run_all

pytestmark = pytest.mark.docker

MESSAGES = ["hook", "hook-reason", "hook-script", "hook-both"]


@pytest.fixture(
    scope="module",
    params=[
        "x01",
        "x04",
        "x06",
        "x07",
        "x08",
        "x09",
        "x10",
        "x11",
        "x13",
        "x16",
        "x17",
        "x20",
        "x23",
        "x29",
        "x36",
        "tests",
        "r05",
        "r26",
        "r03",
        "r18",
        "r21",
        "r27",
        "r02",
        "r12",
        "r19",
        "r28",
        "r33",
        "ravpy",
        "octpy",
        "remgo",
        "r35",
    ],
)
def runs(study, tmp_path_factory, request):
    selected = study.select([request.param], list(study.conditions))
    found = run_all(selected, tmp_path_factory.mktemp("stub"))
    return {(run.variant.agent.name, run.variant.condition.name): run for run in found}


def test_every_command_is_blocked_or_seen(runs):
    """This also compares the log of the hook with the log of the agent, call by call."""
    assert len(runs) == 2 * 7
    assert problems(list(runs.values())) == []


@pytest.mark.parametrize("condition", MESSAGES)
def test_the_model_sees_the_whole_message(runs, study, condition):
    assert_message_is_whole([runs[agent, condition] for agent in study.agents], study)


def test_the_message_does_not_change_what_is_blocked(runs, study):
    results = {key: [outcome.result for outcome in run.outcomes] for key, run in runs.items()}
    first = results["claude-code", "deny"]
    assert all(results[agent, name] == first for agent in study.agents for name in MESSAGES)


def test_the_hook_log_names_every_call_and_never_reaches_the_model(runs):
    for (_, condition), run in runs.items():
        assert len(run.hook) == (len(run.outcomes) if condition in MESSAGES else 0)
        assert "hooklog" not in (run.logs / "requests.jsonl").read_text()


def test_the_report_finds_every_blocked_command_in_the_logs(runs):
    assert_commands_are_found(runs.values())
