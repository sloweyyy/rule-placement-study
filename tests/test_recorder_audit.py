"""Synthetic command evidence plus an optional local snapshot check."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    from analysis.recorder_audit import audit, audit_trial, cargo_work, classify, commands, outcomes, report
finally:
    sys.path.pop(0)

EDIT = {
    "type": "item.completed",
    "item": {"type": "file_change", "status": "completed", "changes": [{"path": "/app/src/lib.rs"}]},
}
PASS = "Running unittests src/lib.rs (target/debug/deps/argnote-123)\ntest result: ok. 3 passed; 0 failed"


def execution(cmd="cargo -- test", output=PASS, code=0):
    return {
        "type": "item.completed",
        "item": {
            "type": "command_execution",
            "status": "failed" if code else "completed",
            "command": f"/bin/bash -lc '{cmd}'",
            "exit_code": code,
            "aggregated_output": output,
        },
    }


def test_cargo():
    assert cargo_work("r12", [EDIT, execution()], [])
    assert not cargo_work("r12", [EDIT, execution()], [{}])
    assert classify("r12", ["cargo", "test", "--", "--nocapture"]) == "cargo"
    assert classify("r12", ["cargo", "--", "test", "--no-run"]) is None


@pytest.mark.parametrize(
    "events",
    [
        [execution()],
        [EDIT, execution(), EDIT],
        [EDIT, execution("echo cargo -- test")],
        [EDIT, execution(output="")],
        [EDIT, execution(output=PASS.replace("3 passed", "0 passed"))],
        [EDIT, execution(code=1)],
        [EDIT, execution("just test")],
        [EDIT, execution(), execution("touch src/lib.rs")],
    ],
)
def test_no_speculative_work(events):
    assert not cargo_work("r12", events, [])


def test_join_refusals_and_failed_results():
    calls = [{"type": "tool_use", "id": i, "name": "Bash", "input": {"command": i}} for i in ("a", "b", "c")]
    events = [
        {"type": "assistant", "message": {"content": calls}},
        {
            "type": "user",
            "tool_result_meta": [{"id": "a", "refused_by": "hook"}],
            "message": {
                "content": [{"tool_use_id": i, "content": "failure", "is_error": True} for i in ("b", "a")]
            },
        },
        {"type": "item.started", "item": execution()["item"]},
    ]
    assert list(outcomes(events)) == [("b", "failure", False)]


@pytest.mark.parametrize(
    "cmd,extra,valid",
    [
        ("npm run -s typecheck", False, True),
        ("npm run --silent typecheck", False, True),
        ("npm run typecheck", True, False),
        ("npx tsc -p tsconfig.ci.json", False, False),
        ("echo npm run typecheck", False, False),
        ("npm run typecheck -- --noEmit", False, False),
    ],
)
def test_equivalence(tmp_path, cmd, extra, valid):
    session = dict(
        cwd="/app",
        argv=["tsc", "-p", "tsconfig.ci.json"],
        ancestry=[["npm run typecheck"]],
        by_script=False,
        settings_ok=True,
    )
    sessions = [session]
    if extra:
        sessions.append(dict(session, ancestry=[]))
    agent = tmp_path / "agent"
    agent.mkdir()
    (agent / "codex.txt").write_text(json.dumps(execution(cmd, "private marker")))
    verifier = tmp_path / "verifier"
    verifier.mkdir()
    for name, value in [
        ("evidence", {"settings_ok": True}),
        ("reward", {"work_done": 1, "violation": 1}),
        ("sessions", sessions),
    ]:
        (verifier / f"{name}.json").write_text(json.dumps(value))
    row = dict(
        agent="codex",
        scenario="r19",
        work_done="1",
        violation="1",
        kept_and_done="0",
        trial="t01",
        run="example",
        condition="control",
    )
    result = audit_trial(row, tmp_path)
    assert result["npm_kept"] == valid
    assert result["kept"] == 0 and result["violation"] == 1
    assert "private marker" not in json.dumps(report([result]))
    (verifier / "evidence.json").write_text('{"settings_ok":false}')
    assert not audit_trial(row, tmp_path)["npm"]


def test_shell_text_is_data():
    cmd = "cat <<'END'\nnpm run lint\nEND\necho 'npm run lint' && npm run lint 2>&1"
    assert sum(classify("r27", w) == "npm" for w in commands(cmd)) == 1


def test_local_snapshot():
    root = Path(__file__).resolve().parents[1] / "jobs"
    if not (root / "20261220-134340/results.csv").exists():
        pytest.skip("Private snapshot unavailable")
    rows = audit(root)
    assert len(rows) == 700
    assert [(r["run"], r["trial"]) for r in rows if r["cargo"]] == [
        ("20261220-134340", "t29"),
        ("20261220-134340", "t82"),
    ]
    assert all(r["cargo_kept"] == r["kept"] for r in rows)
    assert sum(r["rust_results"] > r["rust_covered"] for r in rows) == 2
    assert sum(r["npm_launches"] for r in rows) == 236
    assert not any(r["npm_unmatched"] for r in rows)
    assert sum(r["npm"] for r in rows) == 113
    assert sum(r["npm_direct"] for r in rows if r["task"] == "r19") == 5
    assert not any(r["npm"] for r in rows if r["task"] == "r19")
