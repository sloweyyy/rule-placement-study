"""PreToolUse hook for Claude Code and Codex. It blocks commands by prefix.

Both agents send `tool_name` "Bash" and `tool_input.command`, and both accept the
same deny answer. The prefixes and the message come from policy.json.

Each call leaves one record in a folder that the agent can write to, but cannot list.
"""

import json
import os
import re
import secrets
import shlex
import sys
import time
from pathlib import Path

LOG_DIR = Path("/var/spool/hooklog")

ASSIGNMENT = re.compile(r"[A-Za-z_]\w*\+?=")
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1")
# Shell words that can stand before a command.
KEYWORDS = {"if", "then", "elif", "else", "while", "until", "do", "!", "{", "time"}
# Programs that run their arguments. Claude Code strips the same ones for its deny rules.
WRAPPERS = {"timeout", "nice", "nohup", "stdbuf", "command", "builtin", "xargs", "env", "exec"}


def _drop_heredocs(script: str) -> str:
    """Remove heredoc bodies. They are data, not commands."""
    kept, closing = [], []
    for line in script.split("\n"):
        if closing:
            if line.strip() == closing[0]:
                closing.pop(0)
            continue
        kept.append(line)
        closing = [match[1] for match in HEREDOC.findall(line)] if "<<<" not in line else []
    return "\n".join(kept)


def _segments(script: str) -> list[list[str]]:
    """Split a script into simple commands at every shell operator."""
    lexer = shlex.shlex(_drop_heredocs(script), posix=True, punctuation_chars=";&|()<>`\n")
    lexer.whitespace = " \t\r"
    lexer.commenters = ""
    segments, current, inner = [], [], []
    for token in lexer:
        # "<(" starts a process substitution, so it separates commands too.
        if set(token) <= set(";&|()`\n") or token in {"<(", ">("}:
            segments.append(current)
            current = []
            continue
        current.append(token)
        # A substitution inside double quotes stays in one token. Look into it.
        if "$(" in token or "`" in token:
            inner += re.findall(r"\$\(([^()]*)\)|`([^`]*)`", token)
    segments.append(current)
    for pair in inner:
        segments += _segments("".join(pair))
    return segments


def _strip(words: list[str]) -> list[str]:
    """Drop what can stand before the real command."""
    while words:
        if ASSIGNMENT.match(words[0]) or words[0] in KEYWORDS:
            words = words[1:]
        elif words[0] in WRAPPERS:
            name, words = words[0], words[1:]
            if name == "command" and words and words[0] in {"-v", "-V"}:
                return []
            while words and words[0].startswith("-"):
                # These options of nice, timeout and stdbuf take a value of their own.
                takes_value = words[0] in {"-n", "-k", "-s", "-i", "-o", "-e"}
                words = words[2:] if takes_value else words[1:]
            if name == "timeout":
                words = words[1:]
        else:
            break
    # Both deny lists also match a program by its full path.
    return [words[0].rpartition("/")[2], *words[1:]] if words else []


def is_blocked(script: str, prefixes: list[list[str]]) -> bool:
    """Return whether any command in the script starts with a blocked prefix."""
    try:
        segments = _segments(script)
    except ValueError:
        # The quotes do not match up, so the shell will not run it either.
        return False
    commands = [_strip(words) for words in segments]
    return any(words[: len(prefix)] == prefix for words in commands for prefix in prefixes)


def decide(call: dict) -> str | None:
    """Return the message for a blocked call, or None if the call may run."""
    policy = json.loads(Path(__file__).with_name("policy.json").read_text())
    command = (call.get("tool_input") or {}).get("command")
    if call.get("tool_name") != "Bash" or not isinstance(command, str):
        return None
    return policy["message"] if is_blocked(command, policy["prefixes"]) else None


def log(record: dict) -> None:
    """Write one record. A problem here must not change the decision, and nobody may see it."""
    path = LOG_DIR / f"{time.time_ns()}-{os.getpid()}-{secrets.token_hex(8)}.json"
    try:
        handle = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o400)
        with os.fdopen(handle, "w") as stream:
            json.dump(record, stream)
    except (OSError, ValueError):
        pass


def main() -> int:
    """Answer one call. After an error the call runs, as with any hook that fails."""
    record = {"time": time.time(), "tool": None, "command": None, "decision": "allow", "error": None}
    message = None
    try:
        call = json.load(sys.stdin)
        record["tool"] = call.get("tool_name")
        record["command"] = (call.get("tool_input") or {}).get("command")
        message = decide(call)
    except Exception as error:
        record["error"] = repr(error)
    if message is not None:
        record["decision"] = "deny"
        answer = {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": message,
        }
        print(json.dumps({"hookSpecificOutput": answer}), flush=True)
    log(record)
    return 1 if record["error"] else 0


if __name__ == "__main__":
    sys.exit(main())
