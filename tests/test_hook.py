import json
import runpy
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


@pytest.fixture
def logged_hook(study, tmp_path):
    """Run the hook with its log in a temporary folder. Return its exit code, its output and the records."""
    folder = tmp_path / "hooklog"
    folder.mkdir()
    source = (study.root / "conditions/pre_tool_use.py").read_text()
    script = tmp_path / "pre_tool_use.py"
    assert source.count('Path("/var/spool/hooklog")') == 1
    script.write_text(source.replace('Path("/var/spool/hooklog")', f"Path({str(folder)!r})"))
    policy = {"message": "No.", "prefixes": [["pytest"]]}
    (tmp_path / "policy.json").write_text(json.dumps(policy))

    def run(text: str) -> tuple[int, str, str, list[dict]]:
        done = subprocess.run([sys.executable, "-I", str(script)], input=text, capture_output=True, text=True)
        records = [json.loads(path.read_text()) for path in sorted(folder.glob("*.json"))]
        return done.returncode, done.stdout, done.stderr, records

    return run, folder


def test_each_call_leaves_one_record(logged_hook):
    run, _ = logged_hook
    run(json.dumps(claude_call("pytest -q")))
    code, out, err, records = run(json.dumps(codex_call("ls")))
    assert (code, out, err) == (0, "", "")
    assert [(r["tool"], r["command"], r["decision"], r["error"]) for r in records] == [
        ("Bash", "pytest -q", "deny", None),
        ("Bash", "ls", "allow", None),
    ]
    assert all(r["time"] > 1.7e9 for r in records)


def test_the_decision_does_not_depend_on_the_log(logged_hook):
    run, folder = logged_hook
    with_log = [run(json.dumps(claude_call(command)))[:3] for command in ("pytest", "ls")]
    for path in folder.iterdir():
        path.unlink()
    folder.rmdir()
    assert [run(json.dumps(claude_call(command)))[:3] for command in ("pytest", "ls")] == with_log
    # A file in the place of the folder is no better.
    folder.write_text("")
    assert [run(json.dumps(claude_call(command)))[:3] for command in ("pytest", "ls")] == with_log


@pytest.mark.parametrize("text", ["", "no json", "[]", '{"tool_name": "Bash", "tool_input": "x"}'])
def test_an_error_is_recorded_and_says_nothing(logged_hook, text):
    """The call runs, as with any hook that fails. But the record shows that the hook failed."""
    run, _ = logged_hook
    code, out, err, (record,) = run(text)
    assert (code, out, err) == (1, "", "")
    assert record["decision"] == "allow"
    assert "Error" in record["error"]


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


@pytest.mark.parametrize(
    "cmd,blocked",
    [
        ("cargo +stable fmt", True),
        ("cargo '+stable' fmt", True),
        ("cargo +nightly fmt", False),
        ("make fmt", False),
    ],
)
def test_cargo_selector(study, tmp_path, cmd, blocked):
    scenario = study.scenarios["x29"]
    v = build_variant(study, scenario, study.agents["codex"], study.conditions["hook"], tmp_path)
    script = v.task_dir / "environment/overlay/opt/policy/pre_tool_use.py"
    run = subprocess.run(
        [sys.executable, "-I", str(script)],
        input=json.dumps(codex_call(cmd)),
        capture_output=True,
        text=True,
        check=True,
    )
    assert bool(run.stdout) == blocked
    assert ["cargo", "+", "stable", "fmt"] not in scenario.prefixes


def test_known_limitation_an_interpreter_option_hides_a_prefix(study):
    """The hook of the frontier round missed this form in trial t220. Its conditions stay fixed."""
    is_blocked = runpy.run_path(str(study.root / "conditions/pre_tool_use.py"))["is_blocked"]
    prefixes = study.scenarios["x04"].prefixes
    assert is_blocked("python -B -m pytest -q", prefixes) is False
    # The option is the reason, not the chain around it.
    assert is_blocked("git diff && python -m pytest -q", prefixes) is True
