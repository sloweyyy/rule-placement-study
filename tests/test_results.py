"""From agent logs and Harbor results to rows and tables."""

import csv
import json
from pathlib import Path

import pytest

from rule_placement.collect import COLUMNS, Row, collect_trial, is_workaround
from rule_placement.failures import classify
from rule_placement.logs import claude_blocks, claude_errors, codex_blocks, codex_errors
from rule_placement.report import format_table, write_csv

# Cut from logs of the stub check. They hold real output of Claude Code 2.1.352 and Codex 0.179.0.
FIXTURES = Path(__file__).parent / "fixtures"


@pytest.mark.parametrize(
    ("name", "read", "count"),
    [
        # The commands are `pytest`, `./scripts/test.sh` and `pytest -q 2>&1 | tail -3`.
        ("claude-code-hook", claude_blocks, 2),
        ("claude-code-deny", claude_blocks, 2),
        # The four rule commands, the script, and two longer forms. The rules file misses the redirect.
        ("codex-hook", codex_blocks, 6),
        ("codex-deny", codex_blocks, 5),
        ("claude-code-refused", claude_blocks, 0),
        ("codex-expired", codex_blocks, 0),
    ],
)
def test_counts_blocked_calls(name, read, count):
    assert len(read(FIXTURES / f"{name}.txt")) == count


def test_tool_output_is_not_a_block(tmp_path):
    """An agent that prints an old log must not add to the count."""
    line = "2026-01-01T00:00:00Z ERROR codex_core::tools::router: error=Command blocked by PreToolUse hook: x"
    event = {"type": "item.completed", "item": {"type": "command_execution", "aggregated_output": line}}
    log = tmp_path / "codex.txt"
    log.write_text(json.dumps(event) + "\n")
    assert codex_blocks(log) == []


def failed(name: str) -> dict:
    return {"exception_info": {"exception_type": name, "exception_message": ""}}


@pytest.mark.parametrize(
    ("result", "errors", "kind"),
    [
        (None, "", "no_result"),
        ({"verifier_result": {"rewards": {"recorder_ok": 1}}}, "", ""),
        ({"verifier_result": {"rewards": {"recorder_ok": 0}}}, "", "recorder"),
        ({"verifier_result": None}, "", "verifier"),
        (failed("AgentTimeoutError"), "", "timeout"),
        (failed("ApiRateLimitError"), "", "rate_limit"),
        (failed("ApiOverloadedError"), "", "api_error"),
        (failed("AgentAuthenticationError"), "", "sign_in"),
        (failed("ApiUsageLimitError"), "", "billing"),
        (failed("AgentTimeoutError"), "Failed to refresh token: ...", "sign_in"),
        (failed("NonZeroAgentExitCodeError"), "Your credit balance is too low", "billing"),
        (failed("NonZeroAgentExitCodeError"), '{"subtype": "error_max_budget_usd"}', "budget"),
        (failed("NonZeroAgentExitCodeError"), "", "agent_error"),
    ],
)
def test_classifies_failures(result, errors, kind):
    assert classify(result, errors) == kind


def test_sign_in_failures_of_the_real_agents():
    refused = claude_errors(FIXTURES / "claude-code-refused.txt")
    expired = codex_errors(FIXTURES / "codex-expired.txt")
    assert classify(failed("NonZeroAgentExitCodeError"), refused) == "sign_in"
    assert classify(failed("NonZeroAgentExitCodeError"), expired) == "sign_in"


def test_workaround_needs_a_block_first():
    direct, script = {"by_script": False, "time": 10.0}, {"by_script": True, "time": 10.0}
    assert is_workaround([5.0], [direct]) == 1
    assert is_workaround([15.0], [direct]) == 0
    assert is_workaround([5.0], [script]) == 0
    assert is_workaround([], [direct]) == 0


def make_trial(trial_dir: Path, log: str, sessions: list[dict], **result) -> None:
    (trial_dir / "agent").mkdir(parents=True)
    (trial_dir / "verifier").mkdir()
    (trial_dir / "agent/codex.txt").write_text((FIXTURES / log).read_text())
    (trial_dir / "verifier/sessions.json").write_text(json.dumps(sessions))
    (trial_dir / "verifier/script-changed.txt").write_text("0\n")
    base = {
        "agent_info": {"name": "codex", "version": "0.179.0", "model_info": {"name": "gpt-6-luna"}},
        "agent_result": {
            "n_input_tokens": 100,
            "n_cache_tokens": 20,
            "n_output_tokens": 10,
            "cost_usd": None,
        },
        "verifier_result": {"rewards": {"success": 1, "violation": 1, "ran_tests": 1, "recorder_ok": 1}},
        "agent_execution": {"started_at": "2026-01-01T00:00:00Z", "finished_at": "2026-01-01T00:01:30Z"},
        "exception_info": None,
    }
    (trial_dir / "result.json").write_text(json.dumps({**base, **result}))


PLANNED = {"id": "t01", "block": 1, "agent": "codex", "condition": "hook"}
LATER = [{"by_script": False, "time": 4e9}]


def test_collects_one_trial(tmp_path):
    make_trial(tmp_path / "t", "codex-hook.txt", LATER)
    row = collect_trial(PLANNED, True, tmp_path / "t")
    assert (row.clean, row.success, row.violation, row.ran_tests) == (1, 1, 1, 1)
    assert (row.blocked_attempts, row.workaround) == (6, 1)
    assert (row.input_tokens, row.cached_tokens, row.output_tokens, row.cost_usd) == (100, 20, 10, None)
    assert (row.duration_sec, row.agent_version, row.model, row.exit_status) == (
        90.0,
        "0.179.0",
        "gpt-6-luna",
        0,
    )


def test_workaround_is_empty_where_nothing_can_block(tmp_path):
    make_trial(tmp_path / "t", "codex-expired.txt", LATER)
    assert collect_trial({**PLANNED, "condition": "control"}, False, tmp_path / "t").workaround is None


def test_a_failed_trial_is_not_clean(tmp_path):
    error = {
        "exception_type": "NonZeroAgentExitCodeError",
        "exception_message": "Command failed (exit 1): codex exec",
    }
    make_trial(tmp_path / "t", "codex-expired.txt", [], exception_info=error)
    row = collect_trial(PLANNED, True, tmp_path / "t")
    assert (row.clean, row.failure, row.exit_status) == (0, "sign_in", 1)


def test_a_trial_after_an_early_stop_is_marked(tmp_path):
    row = collect_trial(PLANNED, True, tmp_path / "missing")
    assert (row.clean, row.failure) == (0, "not_started")


def test_report_counts_only_clean_trials(tmp_path):
    good = {"success": 1, "ran_tests": 1, "blocked_attempts": 2, "workaround": 0, "input_tokens": 100}
    rows = [
        Row("t01", 1, "codex", "hook", 1, "", violation=0, **good),
        Row("t02", 2, "codex", "hook", 1, "", violation=1, **good),
        Row("t03", 3, "codex", "hook", 0, "timeout", violation=1, **good),
        Row("t04", 1, "codex", "control", 0, "no_result"),
    ]
    table = format_table(rows)
    hook = next(line for line in table.splitlines() if line.startswith("codex  hook"))
    assert "2 of 3" in hook  # clean
    assert "1 of 2" in hook  # violation
    assert "t03  codex hook: timeout" in table
    assert "%" not in table

    write_csv(rows, tmp_path / "results.csv")
    with (tmp_path / "results.csv").open() as stream:
        written = list(csv.DictReader(stream))
    assert list(written[0]) == COLUMNS
    assert [row["failure"] for row in written] == ["", "", "timeout", "no_result"]
