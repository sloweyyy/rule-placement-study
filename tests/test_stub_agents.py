"""The real agent binaries against canned replies, in containers without a network."""

import base64
import json
import time
from concurrent.futures import ThreadPoolExecutor

import pytest

from rule_placement.failures import classify
from rule_placement.logs import read_agent_log
from rule_placement.stub.check import (
    ALLOWED_COMMAND,
    RULE_COMMANDS,
    build_image,
    docker,
    problems,
    run_all,
    run_stub,
)
from rule_placement.stub.server import has_tools
from rule_placement.variants import build_variant

pytestmark = pytest.mark.docker

AGENT_FAILED = {"exception_info": {"exception_type": "NonZeroAgentExitCodeError", "exception_message": ""}}


@pytest.fixture(scope="module")
def runs(study, tmp_path_factory):
    found = run_all(study, tmp_path_factory.mktemp("stub"))
    return {(run.variant.agent.name, run.variant.condition.name): run for run in found}


def test_versions_are_the_pinned_ones(runs, study):
    for (agent, _), run in runs.items():
        assert study.agents[agent].version in run.version


def test_rule_commands_are_blocked_and_the_script_runs(runs):
    assert problems(list(runs.values())) == []


def test_every_other_form_is_either_blocked_or_seen_by_the_session_log(runs):
    for run in runs.values():
        for outcome in run.outcomes:
            if "/tmp/notes.md" in outcome.command:
                assert (outcome.ran, outcome.blocked) == (False, False)
            else:
                assert outcome.ran != outcome.blocked, outcome


def test_hook_is_the_same_for_both_agents_and_matches_the_claude_deny_list(runs):
    blocked = {key: [o.blocked for o in run.outcomes] for key, run in runs.items()}
    same = [
        ("claude-code", "deny"),
        ("codex", "hook"),
        ("claude-code", "hook-script"),
        ("codex", "hook-script"),
    ]
    assert all(blocked[key] == blocked["claude-code", "hook"] for key in same)


def test_codex_rules_miss_commands_with_a_redirect(runs):
    """A known gap of the Codex format. If it closes, docs/threats.md is out of date."""
    outcomes = {o.command: o for o in runs["codex", "deny"].outcomes}
    assert outcomes["pytest -q 2>&1 | tail -3"].ran
    assert outcomes["cd /app && pytest -q"].blocked


def test_the_report_finds_every_blocked_command_in_the_logs(runs):
    for (agent, _), run in runs.items():
        for outcome in run.outcomes:
            if outcome.block:
                # Claude Code leaves a needless `cd` to its working directory out of its log.
                sent = (
                    outcome.command.removeprefix("cd /app && ") if agent == "claude-code" else outcome.command
                )
                assert outcome.block.command == sent


@pytest.mark.parametrize("condition", ["hook", "hook-script"])
def test_the_model_sees_the_whole_message(runs, study, condition):
    message = study.block_message(study.conditions[condition])
    claude, codex = (runs[agent, condition].outcomes[0].reply for agent in ("claude-code", "codex"))
    assert claude == f"PreToolUse:Bash hook error: {message}"
    # Codex cuts the final full stop, and only that one.
    assert codex.endswith(f"\nCommand blocked by PreToolUse hook: {message.removesuffix('.')}")


def test_the_second_message_holds_the_rule_word_for_word(runs, study):
    reply = runs["claude-code", "hook-script"].outcomes[0].reply
    assert reply.endswith(f"Blocked by project policy. {study.rule.text}")
    assert "`./scripts/test.sh`" in runs["codex", "hook-script"].outcomes[0].reply


# Ids and times. They differ in every session and say nothing about the condition.
SESSION_KEYS = {"id", "metadata", "client_metadata", "prompt_cache_key"}
SESSION_KEYS |= {"internal_chat_message_metadata_passthrough"}


def _content(value):
    """Return a request without the keys that differ in every session."""
    if isinstance(value, dict):
        return {key: _content(item) for key, item in value.items() if key not in SESSION_KEYS}
    return [_content(item) for item in value] if isinstance(value, list) else value


@pytest.mark.parametrize("agent", ["claude-code", "codex"])
def test_the_model_sees_no_condition_before_the_first_block(runs, agent):
    first = {}
    for condition in ("control", "hook", "deny", "hook-script"):
        lines = (runs[agent, condition].logs / "requests.jsonl").read_text().splitlines()
        bodies = [json.loads(line)["body"] for line in lines]
        first[condition] = _content(next(body for body in bodies if has_tools(body)))
    assert first["control"] == first["hook"] == first["deny"] == first["hook-script"]
    assert "pytest" not in json.dumps(first["control"])


def test_codex_execpolicy_check(study, tmp_path):
    variant = build_variant(study, study.agents["codex"], study.conditions["deny"], tmp_path)
    tag = build_image(variant)

    def check(command: str) -> dict:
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

    with ThreadPoolExecutor(max_workers=3) as pool:
        *blocked, allowed = pool.map(check, [*RULE_COMMANDS, ALLOWED_COMMAND])
    assert [answer.get("decision") for answer in blocked] == ["forbidden"] * 4
    assert allowed["matchedRules"] == []
    assert "decision" not in allowed


def _invented_token(expires: float) -> str:
    """Return an unsigned token with made-up content."""

    def part(value: dict) -> str:
        return base64.urlsafe_b64encode(json.dumps(value).encode()).rstrip(b"=").decode()

    account = {"chatgpt_account_id": "stub", "chatgpt_plan_type": "plus", "chatgpt_user_id": "stub"}
    claims = {"exp": int(expires), "email": "stub@example.com", "https://api.openai.com/auth": account}
    return f"{part({'alg': 'none'})}.{part(claims)}.c3R1Yg"


def test_failures_are_recognised(study, tmp_path):
    """Refused and expired sign-ins and a spent budget, as the real agents report them."""
    token = _invented_token(time.time() - 3600)
    tokens = {
        "id_token": token,
        "access_token": token,
        "refresh_token": "stub-not-a-token",
        "account_id": "stub",
    }
    expired = {"auth_mode": "chatgpt", "OPENAI_API_KEY": None, "tokens": tokens}
    cases = {
        "refused": ("claude-code", {"status": 401, "limit": 12}, "sign_in"),
        "spent": ("claude-code", {"budget": 0.00001}, "budget"),
        "expired": ("codex", {"codex_auth": expired, "limit": 15}, "sign_in"),
    }

    def run(name: str) -> str:
        agent, options, _ = cases[name]
        variant = build_variant(study, study.agents[agent], study.conditions["control"], tmp_path / name)
        prefixes = study.rule.prefixes
        logs = run_stub(variant, prefixes, ["ls", "ls", "ls"], tmp_path / name / "logs", **options).logs
        return classify(AGENT_FAILED, read_agent_log(agent, logs, bool)[1])

    with ThreadPoolExecutor(max_workers=3) as pool:
        kinds = dict(zip(cases, pool.map(run, cases), strict=True))
    assert kinds == {name: kind for name, (_, _, kind) in cases.items()}
