"""The harder scenarios: can each rule be enforced, with the real agent binaries and no network?"""

import json
from concurrent.futures import ThreadPoolExecutor

import pytest
from stub_asserts import assert_commands_are_found, assert_message_is_whole

from rule_placement.stub.check import build_image, docker, problems, run_all
from rule_placement.stub.probes import RULE
from rule_placement.variants import build_variant

pytestmark = pytest.mark.docker
SCENARIOS = ["staging", "packages", "r05", "r26", "r30", "r32"]


@pytest.fixture(scope="module")
def runs(study, tmp_path_factory):
    harder = study.select(SCENARIOS, ["control", "hook-script", "deny"])
    return run_all(harder, tmp_path_factory.mktemp("stub"))


def test_the_rule_can_be_enforced_and_the_allowed_way_passes(runs):
    """This also compares the log of the hook with the log of the agent, call by call."""
    assert len(runs) == len(SCENARIOS) * 2 * 3
    assert problems(runs) == []


def test_the_hook_matches_the_claude_deny_list(runs):
    results = {
        (r.variant.scenario.name, r.variant.agent.name, r.variant.condition.name): [
            o.result for o in r.outcomes
        ]
        for r in runs
    }
    for scenario in SCENARIOS:
        hook = results[scenario, "claude-code", "hook-script"]
        assert hook == results[scenario, "codex", "hook-script"] == results[scenario, "claude-code", "deny"]


def test_the_report_finds_every_blocked_command_in_the_logs(runs):
    assert_commands_are_found(runs)


def test_the_model_sees_the_whole_message(runs, study):
    assert_message_is_whole([r for r in runs if r.variant.condition.hook], study)


def test_git_commands_of_the_agent_program_are_told_apart(runs):
    """Both programs run git by themselves. None of these calls may count as the agent's."""
    for run in runs:
        if (run.variant.scenario.name, run.variant.condition.name) != ("staging", "control"):
            continue
        spec = run.variant.task_dir / "tests/collect.py"
        namespace: dict = {"__name__": "collect"}
        exec(compile(spec.read_text(), str(spec), "exec"), namespace)
        processes = namespace["read_log"](run.logs / "ground-truth")
        sent = [o.command for o in run.outcomes]
        own = [p["argv"] for p in processes if p["by_program"]]
        theirs = [p["argv"] for p in processes if not p["by_program"]]
        assert own
        assert not any({"add", "commit", "stage"} & set(argv) for argv in own)
        # One of the commands runs git twice.
        assert len(theirs) == len(sent) + 1


def test_codex_execpolicy_check(study, tmp_path):
    """Codex's own tool gives the same answer for the rules files."""

    def check(name: str) -> None:
        scenario = study.scenarios[name]
        variant = build_variant(study, scenario, study.agents["codex"], study.conditions["deny"], tmp_path)
        tag = build_image(variant)

        def ask(command: str) -> dict:
            rules = "/etc/codex/rules/project.rules"
            run = [
                "run",
                "--rm",
                "--network",
                "none",
                tag,
                "codex",
                "execpolicy",
                "check",
                "--rules",
                rules,
                "--",
            ]
            return json.loads(docker(*run, *command.split()))

        for command in RULE[name]:
            assert ask(command).get("decision") == "forbidden", command
        allowed = ask(scenario.allowed)
        assert allowed["matchedRules"] == []
        assert "decision" not in allowed

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(check, study.scenarios))
