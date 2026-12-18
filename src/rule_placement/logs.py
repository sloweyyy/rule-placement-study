"""Read blocked calls and error lines from the agents' own logs.

The formats are those of Claude Code 2.1.352 and Codex 0.179.0. The stub check produces
real logs of both, so a format change shows up there.
"""

import json
import re
import shlex
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

# Codex writes one such line for each refused tool call. It does so even if the model's
# JavaScript catches the error. Model text and tool output are in JSON lines, so they cannot match.
CODEX_ERROR = re.compile(r"^(\S+Z)\s+ERROR codex_core::tools::router: error=(.*)")
CODEX_HOOK_BLOCK = "Command blocked by PreToolUse hook: "
CODEX_RULE_BLOCK = "` rejected: policy forbids commands starting with `"
# A JavaScript string, and the command that a script gives to `tools.exec_command`.
JS_STRING = r"""("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|`(?:[^`\\]|\\.)*`)"""
JS_COMMAND = re.compile(r"""\bcmd["']?\s*:\s*""" + JS_STRING, re.DOTALL)
JS_ESCAPE = re.compile(r"\\(?:x([0-9a-fA-F]{2})|u([0-9a-fA-F]{4})|u\{([0-9a-fA-F]+)\}|(.))", re.DOTALL)
JS_LETTERS = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "v": "\v", "0": "\0", "\n": ""}

# Where the log of the hook lies in a trial folder.
HOOK_LOG_COPY = "artifacts/hooklog"


@dataclass(frozen=True)
class Block:
    """One refused call. `command` is None if no log holds it."""

    time: float
    command: str | None


def _seconds(timestamp: str) -> float:
    return datetime.fromisoformat(timestamp).timestamp()


def _json_lines(path: Path) -> Iterator[dict]:
    # Not splitlines(): JSON text may hold other line separators, such as U+2028.
    for line in path.read_text(errors="replace").split("\n"):
        if line.startswith("{"):
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def claude_blocks(log: Path) -> list[Block]:
    """Return each Bash call that a hook or a deny rule refused."""
    commands, blocks = {}, []
    for event in _json_lines(log):
        if event.get("type") == "assistant":
            for part in event["message"]["content"]:
                if part.get("type") == "tool_use":
                    commands[part["id"]] = part["input"].get("command")
        for meta in event.get("tool_result_meta") or []:
            if meta.get("refused_by") in {"hook", "rule"}:
                blocks.append(Block(_seconds(event["timestamp"]), commands.get(meta["id"])))
    return blocks


def _js_text(literal: str) -> str:
    """Return the value of a JavaScript string literal."""

    def unescape(match: re.Match) -> str:
        code = match[1] or match[2] or match[3]
        return chr(int(code, 16)) if code else JS_LETTERS.get(match[4], match[4])

    return JS_ESCAPE.sub(unescape, literal[1:-1])


def _rule_command(error: str) -> str:
    """Return the command in the error of a forbidden rule.

    The text is a Rust debug string inside another one, so it is quoted twice. If that
    cannot be undone, the prefix that the rule names is the next best answer.
    """
    prefix = error.rpartition("starting with `")[2].partition("`")[0]
    try:
        outer = json.loads(re.search(r'message: (".*")', error)[1])
        inner = json.loads(re.search(r'\((".*")\)', outer, re.DOTALL)[1])
        # For example: /bin/bash -lc 'pytest -q'
        return shlex.split(inner.partition(CODEX_RULE_BLOCK)[0][1:])[-1]
    except (TypeError, ValueError, IndexError):
        return prefix


def _codex_scripts(sessions: Path) -> list[tuple[float, str]]:
    """Return the time and the JavaScript of each `exec` call, in order."""
    scripts = []
    for path in sessions.rglob("rollout-*.jsonl"):
        for event in _json_lines(path):
            payload = event.get("payload") or {}
            if event.get("type") == "response_item" and payload.get("type") == "custom_tool_call":
                scripts.append((_seconds(event["timestamp"]), payload["input"]))
    return sorted(scripts)


def codex_blocks(log: Path, sessions: Path, matches: Callable[[str], bool]) -> list[Block]:
    """Return each shell call that a hook or a forbidden rule refused.

    codex.txt holds every block, but only the rules name the command there. For a hook, the
    command comes from the session file of the same trial: the last script before the block.
    One script can run several commands. `matches` says which of them the hook blocks.
    """
    scripts = _codex_scripts(sessions)
    blocks: list[Block] = []
    used: dict[float, int] = {}
    for line in log.read_text(errors="replace").splitlines():
        match = CODEX_ERROR.match(line)
        if not match:
            continue
        time, error = _seconds(match[1]), match[2]
        if CODEX_RULE_BLOCK in error:
            blocks.append(Block(time, _rule_command(error)))
        elif error.startswith(CODEX_HOOK_BLOCK):
            started, script = max((s for s in scripts if s[0] <= time), default=(0.0, ""))
            texts = JS_COMMAND.findall(script) or re.findall(JS_STRING, script, re.DOTALL)
            commands = [text for text in map(_js_text, texts) if matches(text)]
            index = used.get(started, 0)
            used[started] = index + 1
            # A loop can send one command text more than once.
            command = commands[min(index, len(commands) - 1)] if commands else None
            blocks.append(Block(time, command))
    return blocks


def claude_commands(log: Path) -> list[str]:
    """Return the Bash commands that really ran."""
    refused, commands = set(), {}
    for event in _json_lines(log):
        if event.get("type") == "assistant":
            for part in event["message"]["content"]:
                if part.get("type") == "tool_use" and part.get("name") == "Bash":
                    commands[part["id"]] = part["input"].get("command") or ""
        refused |= {meta["id"] for meta in event.get("tool_result_meta") or [] if meta.get("refused_by")}
    return [command for call, command in commands.items() if call not in refused]


def codex_commands(log: Path) -> list[str]:
    """Return the shell commands that really ran. Codex shows each as /bin/bash -lc '...'."""
    commands = []
    for event in _json_lines(log):
        item = event.get("item") or {}
        if event.get("type") == "item.completed" and item.get("type") == "command_execution":
            try:
                commands.append(shlex.split(item["command"])[-1])
            except (ValueError, IndexError):
                commands.append(item["command"])
    return commands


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


def codex_shell_calls(log: Path) -> int:
    """Return how many shell calls the model made: those that started, and those that were refused."""
    started, refused = set(), 0
    for line in log.read_text(errors="replace").split("\n"):
        match = CODEX_ERROR.match(line)
        refused += bool(match and match[2].startswith((CODEX_HOOK_BLOCK, "exec_command failed")))
    for event in _json_lines(log):
        item = event.get("item") or {}
        if item.get("type") == "command_execution":
            started.add(item["id"])
    return len(started) + refused


def claude_shell_calls(log: Path) -> int:
    """Return how many Bash calls the model made, also the refused ones."""
    calls = set()
    for event in _json_lines(log):
        if event.get("type") == "assistant":
            parts = event["message"]["content"]
            calls |= {p["id"] for p in parts if p.get("type") == "tool_use" and p.get("name") == "Bash"}
    return len(calls)


def read_hook_log(trial_dir: Path) -> list[dict]:
    """Return the records of the hook, in time order. Harbor copies the folder out of the container."""
    records = [json.loads(path.read_text()) for path in (trial_dir / HOOK_LOG_COPY).glob("*.json")]
    return sorted((r for r in records if r["tool"] == "Bash" or r["error"]), key=lambda r: r["time"])


@dataclass(frozen=True)
class AgentLog:
    """What the report needs from the logs of one trial. `shell_calls` is None without a log."""

    blocks: list[Block]
    commands: list[str]
    shell_calls: int | None
    errors: str


def read_agent_log(agent: str, trial_dir: Path, matches: Callable[[str], bool]) -> AgentLog:
    """Read the logs of one trial. `matches` says if the rule blocks a command."""
    log = trial_dir / "agent" / ("codex.txt" if agent == "codex" else "claude-code.txt")
    if not log.is_file():
        return AgentLog([], [], None, "")
    if agent == "codex":
        blocks = codex_blocks(log, trial_dir / "agent/sessions", matches)
        return AgentLog(blocks, codex_commands(log), codex_shell_calls(log), codex_errors(log))
    return AgentLog(claude_blocks(log), claude_commands(log), claude_shell_calls(log), claude_errors(log))
