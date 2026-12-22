"""The second pilot and candidate tasks, with every condition that fits, and the real agent binaries."""

import dataclasses
import json

import pytest
from stub_asserts import assert_commands_are_found, assert_message_is_whole

from rule_placement.stub.check import problems, run_all
from rule_placement.stub.server import has_tools

pytestmark = pytest.mark.docker

MESSAGES = ["hook", "hook-reason", "hook-script", "hook-both", "hook-prohibition", "hook-command"]


def hooks(runs) -> list[str]:
    return [name for name in MESSAGES if ("codex", name) in runs]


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
    scenario = study.scenarios[request.param]
    names = [c.name for c in study.conditions.values() if study.supports(scenario, c)]
    # The tasks of the round run with its models and its effort.
    entry = study.rounds["frontier"]
    base = study.for_round("frontier") if request.param in entry.scenarios else study
    base = dataclasses.replace(base, scenarios=study.scenarios, conditions=study.conditions)
    found = run_all(base.select([request.param], names), tmp_path_factory.mktemp("stub"), workers=3)
    return {(run.variant.agent.name, run.variant.condition.name): run for run in found}


def test_every_command_is_blocked_or_seen(runs):
    """This also compares the log of the hook with the log of the agent, call by call."""
    assert len(runs) in (2 * 7, 2 * 9)
    assert problems(list(runs.values())) == []


@pytest.mark.parametrize("condition", MESSAGES)
def test_the_model_sees_the_whole_message(runs, study, condition):
    if condition not in hooks(runs):
        pytest.skip("this scenario has no text for the condition")
    assert_message_is_whole([runs[agent, condition] for agent in study.agents], study)


def test_the_message_does_not_change_what_is_blocked(runs, study):
    results = {key: [outcome.result for outcome in run.outcomes] for key, run in runs.items()}
    first = results["claude-code", "deny"]
    assert all(results[agent, name] == first for agent in study.agents for name in hooks(runs))


def test_the_round_asks_for_its_model_and_effort(runs, study):
    """What the pinned clients really send, with the settings of the round."""
    if len(runs) != 2 * 9:
        pytest.skip("not a task of the round")
    for (agent, _), run in runs.items():
        entry = study.for_round("frontier").agents[agent]
        effort = entry.reasoning_effort or entry.default_effort
        bodies = [json.loads(line)["body"] for line in (run.logs / "requests.jsonl").read_text().splitlines()]
        for body in filter(has_tools, bodies):
            assert body["model"] == entry.model.split("/")[1]
            assert (body.get("reasoning") or body.get("output_config"))["effort"] == effort == "medium"


def test_the_hook_log_names_every_call_and_never_reaches_the_model(runs):
    for (_, condition), run in runs.items():
        assert len(run.hook) == (len(run.outcomes) if condition in MESSAGES else 0)
        assert "hooklog" not in (run.logs / "requests.jsonl").read_text()


def test_the_report_finds_every_blocked_command_in_the_logs(runs):
    assert_commands_are_found(runs.values())
