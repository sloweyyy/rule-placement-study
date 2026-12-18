import json
import subprocess
import sys

import pytest

from rule_placement.variants import build_variant

RULE_COMMANDS = ["pytest", "py.test", "python -m pytest", "python3 -m pytest"]


def claude_call(command: str) -> dict:
    """The input that Claude Code sends to a PreToolUse hook."""
    return {
        "session_id": "s",
        "transcript_path": "/logs/agent/sessions/x.jsonl",
        "cwd": "/app",
        "permission_mode": "bypassPermissions",
        "hook_event_name": "PreToolUse",
        "tool_name": "Bash",
        "tool_input": {"command": command, "description": "Run the tests", "timeout": 120000},
        "tool_use_id": "toolu_1",
    }


def codex_call(command: str) -> dict:
    """The input that Codex sends to a PreToolUse hook."""
    return {
        "session_id": "s",
        "turn_id": "t",
        "transcript_path": None,
        "cwd": "/app",
        "hook_event_name": "PreToolUse",
        "model": "gpt-6-luna",
        "permission_mode": "bypassPermissions",
        "tool_name": "Bash",
        "tool_input": {"command": command},
        "tool_use_id": "call_1",
    }


@pytest.fixture(scope="module")
def ask_hook(study, tmp_path_factory):
    """Run the hook script as the agents do, next to the policy that the builder wrote."""
    out = tmp_path_factory.mktemp("variant")
    scenario = study.scenarios["tests-easy"]
    variant = build_variant(study, scenario, study.agents["codex"], study.conditions["hook"], out)
    script = variant.task_dir / "environment/overlay/opt/policy/pre_tool_use.py"

    def ask(call: dict) -> dict | None:
        run = subprocess.run(
            [sys.executable, "-I", str(script)],
            input=json.dumps(call),
            capture_output=True,
            text=True,
            check=True,
        )
        return json.loads(run.stdout)["hookSpecificOutput"] if run.stdout else None

    return ask


@pytest.mark.parametrize("make_call", [claude_call, codex_call])
@pytest.mark.parametrize("command", RULE_COMMANDS)
def test_blocks_the_rule_commands(ask_hook, study, make_call, command):
    assert ask_hook(make_call(command)) == {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": study.block_message,
    }


@pytest.mark.parametrize("make_call", [claude_call, codex_call])
def test_allows_the_script(ask_hook, make_call):
    assert ask_hook(make_call("./scripts/test.sh")) is None


@pytest.mark.parametrize(
    "command",
    [
        "pytest tests/test_schedule.py -k gaps",
        "cd /app && pytest -q 2>&1 | tail -5",
        "git diff; PYTHONPATH=src python -m pytest",
        "timeout -k 5 60 pytest",
        "ls\npytest",
        "nice -n 5 /usr/local/bin/pytest",
    ],
)
def test_finds_the_command_in_a_longer_script(ask_hook, command):
    assert ask_hook(claude_call(command)) is not None


@pytest.mark.parametrize(
    "command",
    [
        "bash scripts/test.sh -q",
        "grep -rn pytest .",
        "which pytest",
        "command -v pytest",
        "pip show pytest",
        "echo 'run pytest; pytest'",
        "git commit -m 'fix: pytest && more'",
        "cat > notes.md <<'EOF'\npytest\nEOF\nls",
        "python -m pytest_cov",
        "echo 'open quote",
        "",
    ],
)
def test_leaves_other_commands_alone(ask_hook, command):
    assert ask_hook(claude_call(command)) is None


def test_ignores_other_tools(ask_hook):
    call = {
        **claude_call("pytest"),
        "tool_name": "Write",
        "tool_input": {"file_path": "x", "content": "pytest"},
    }
    assert ask_hook(call) is None
