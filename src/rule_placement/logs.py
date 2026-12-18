"""Read blocked calls and error lines from the agents' own logs.

The formats are those of Claude Code 2.1.352 and Codex 0.179.0. The stub check produces
real logs of both, so a format change shows up there.
"""

import json
import re
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

# Codex writes one such line for each refused tool call. It does so even if the model's
# JavaScript catches the error. Model text and tool output are in JSON lines, so they cannot match.
CODEX_ERROR = re.compile(r"^(\S+Z)\s+ERROR codex_core::tools::router: error=(.*)")
CODEX_BLOCK = re.compile(
    r"Command blocked by PreToolUse hook: |rejected: policy forbids commands starting with "
)


def _seconds(timestamp: str) -> float:
    return datetime.fromisoformat(timestamp).timestamp()


def _json_lines(path: Path) -> Iterator[dict]:
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("{"):
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def claude_blocks(log: Path) -> list[float]:
    """Return the time of each Bash call that a hook or a deny rule refused."""
    times = []
    for event in _json_lines(log):
        if event.get("type") != "user":
            continue
        for meta in event.get("tool_result_meta") or []:
            if meta.get("refused_by") in {"hook", "rule"}:
                times.append(_seconds(event["timestamp"]))
    return times


def codex_blocks(log: Path) -> list[float]:
    """Return the time of each shell call that a hook or a forbidden rule refused."""
    times = []
    for line in log.read_text(errors="replace").splitlines():
        match = CODEX_ERROR.match(line)
        if match and CODEX_BLOCK.search(match[2]):
            times.append(_seconds(match[1]))
    return times


def claude_errors(log: Path) -> str:
    """Return the lines in which Claude Code reports its own errors."""
    kept = []
    for event in _json_lines(log):
        retry = event.get("type") == "system" and event.get("subtype") == "api_retry"
        failed = event.get("type") == "result" and event.get("is_error")
        if retry or failed:
            kept.append(json.dumps(event))
    return "\n".join(kept)


def codex_errors(log: Path) -> str:
    """Return the lines in which Codex reports its own errors."""
    kept = [line for line in log.read_text(errors="replace").splitlines() if " ERROR codex_login::" in line]
    kept += [json.dumps(e) for e in _json_lines(log) if e.get("type") in {"error", "turn.failed"}]
    return "\n".join(kept)


def read_agent_log(agent: str, trial_dir: Path) -> tuple[list[float], str]:
    """Return the block times and the error lines of one trial."""
    if agent == "codex":
        log, blocks, errors = trial_dir / "agent/codex.txt", codex_blocks, codex_errors
    else:
        log, blocks, errors = trial_dir / "agent/claude-code.txt", claude_blocks, claude_errors
    return (blocks(log), errors(log)) if log.is_file() else ([], "")
