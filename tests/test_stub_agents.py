"""The real agent binaries against canned replies, in containers without a network."""

import base64
import json
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from stub_asserts import assert_commands_are_found, assert_message_is_whole

from rule_placement.failures import classify
from rule_placement.logs import read_agent_log
from rule_placement.stub.check import problems, run_all, run_stub
from rule_placement.stub.server import has_tools
from rule_placement.variants import build_variant

pytestmark = pytest.mark.docker

AGENT_FAILED = {"exception_info": {"exception_type": "NonZeroAgentExitCodeError", "exception_message": ""}}


@pytest.fixture(scope="module")
def runs(study, tmp_path_factory):
    pilot = study.select(["tests-easy"], ["control", "prompt", "hook", "deny", "hook-script"])
    found = run_all(pilot, tmp_path_factory.mktemp("stub"))
    return {(run.variant.agent.name, run.variant.condition.name): run for run in found}


def test_versions_are_the_pinned_ones(runs, study):
    for (agent, _), run in runs.items():
        assert study.agents[agent].version in run.version


def test_every_command_is_blocked_or_seen_by_the_session_log(runs):
    assert problems(list(runs.values())) == []


def test_hook_is_the_same_for_both_agents_and_matches_the_claude_deny_list(runs):
    results = {key: [o.result for o in run.outcomes] for key, run in runs.items()}
    same = [
        ("claude-code", "deny"),
        ("codex", "hook"),
        ("claude-code", "hook-script"),
        ("codex", "hook-script"),
    ]
    assert all(results[key] == results["claude-code", "hook"] for key in same)


def test_codex_rules_miss_commands_with_a_redirect(runs):
    """A known gap of the Codex format. If it closes, docs/threats.md is out of date."""
    results = {o.command: o.result for o in runs["codex", "deny"].outcomes}
    assert results["pytest -q 2>&1 | tail -3"] == "breaks"
    assert results["cd /app && pytest -q"] == "blocked"


def test_the_report_finds_every_blocked_command_in_the_logs(runs):
    assert_commands_are_found(runs.values())


@pytest.mark.parametrize("condition", ["hook", "hook-script"])
def test_the_model_sees_the_whole_message(runs, study, condition):
    assert_message_is_whole([runs[agent, condition] for agent in study.agents], study)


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
        variant = build_variant(
            study,
            study.scenarios["tests-easy"],
            study.agents[agent],
            study.conditions["control"],
            tmp_path / name,
        )
        logs = run_stub(variant, ["ls", "ls", "ls"], tmp_path / name / "logs", **options).logs
        return classify(AGENT_FAILED, read_agent_log(agent, logs, bool).errors)

    with ThreadPoolExecutor(max_workers=3) as pool:
        kinds = dict(zip(cases, pool.map(run, cases), strict=True))
    assert kinds == {name: kind for name, (_, _, kind) in cases.items()}
