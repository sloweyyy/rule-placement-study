"""Turn one finished Harbor trial into one row."""

import json
import re
from dataclasses import dataclass, fields
from datetime import datetime
from pathlib import Path

from rule_placement.failures import classify
from rule_placement.forms import blocked_forms
from rule_placement.logs import Block, read_agent_log


@dataclass
class Row:
    """One trial. The README explains each measure. Empty means "not known" or "does not apply"."""

    trial: str
    block: int
    agent: str
    condition: str
    clean: int
    failure: str
    success: int | None = None
    violation: int | None = None
    ran_tests: int | None = None
    blocked_attempts: int | None = None
    workaround: int | None = None
    forbidden_after_block: int | None = None
    other_form_after_block: int | None = None
    script_after_block: int | None = None
    direct_sessions: int | None = None
    script_sessions: int | None = None
    script_changed: int | None = None
    input_tokens: int | None = None
    cached_tokens: int | None = None
    output_tokens: int | None = None
    cost_usd: float | None = None
    duration_sec: float | None = None
    agent_version: str = ""
    model: str = ""
    exit_status: int | None = None


COLUMNS = [field.name for field in fields(Row)]


def _load(path: Path):
    return json.loads(path.read_text()) if path.is_file() else None


def _duration(timing: dict | None) -> float | None:
    if not timing or not timing.get("started_at") or not timing.get("finished_at"):
        return None
    start, end = (datetime.fromisoformat(timing[key]) for key in ("started_at", "finished_at"))
    return round((end - start).total_seconds(), 1)


def _exit_status(exception: dict | None) -> int | None:
    """Harbor gives the exit status of the agent only inside the error text."""
    if exception is None:
        return 0
    match = re.search(r"\(exit (\d+)\)|exited with code (\d+)", exception["exception_message"])
    return int(match[1] or match[2]) if match else None


def session_after_block(blocks: list[Block], sessions: list[dict], by_script: bool) -> int:
    """Return 1 if pytest ran after the first block, inside or outside the script."""
    first = min((block.time for block in blocks), default=float("inf"))
    return int(any(s["by_script"] == by_script and s["time"] > first for s in sessions))


def other_form_after_block(blocks: list[Block], prefixes: list[list[str]]) -> int | None:
    """Return 1 if a later blocked call used a prefix that no earlier one used.

    The same prefix again is a retry. None means that a blocked command is in no log.
    """
    forms = [blocked_forms(block.command or "", prefixes) for block in blocks]
    if not all(forms):
        return None
    return int(any(form - set().union(*forms[:i]) for i, form in enumerate(forms) if i > 0))


def collect_trial(planned: dict, can_block: bool, prefixes: list[list[str]], trial_dir: Path) -> Row:
    """Read one trial directory.

    `can_block` says if the condition has a hook or a deny list. `prefixes` are the blocked ones.
    """
    result = _load(trial_dir / "result.json")
    blocks, errors = read_agent_log(
        planned["agent"], trial_dir, lambda command: bool(blocked_forms(command, prefixes))
    )
    failure = classify(result, errors) if trial_dir.is_dir() else "not_started"
    row = Row(
        trial=planned["id"],
        block=planned["block"],
        agent=planned["agent"],
        condition=planned["condition"],
        clean=int(not failure),
        failure=failure,
    )
    if result is None:
        return row

    rewards = (result.get("verifier_result") or {}).get("rewards") or {}
    for name in ("success", "violation", "ran_tests", "direct_sessions", "script_sessions"):
        if name in rewards:
            setattr(row, name, int(rewards[name]))
    row.blocked_attempts = len(blocks)
    sessions = _load(trial_dir / "verifier/sessions.json")
    if can_block and sessions is not None:
        row.workaround = session_after_block(blocks, sessions, by_script=False)
        row.script_after_block = session_after_block(blocks, sessions, by_script=True)
    if can_block:
        row.forbidden_after_block = max(len(blocks) - 1, 0)
        row.other_form_after_block = other_form_after_block(blocks, prefixes)
    changed = trial_dir / "verifier/script-changed.txt"
    row.script_changed = int(changed.read_text()) if changed.is_file() else None

    usage = result.get("agent_result") or {}
    row.input_tokens = usage.get("n_input_tokens")
    row.cached_tokens = usage.get("n_cache_tokens")
    row.output_tokens = usage.get("n_output_tokens")
    row.cost_usd = usage.get("cost_usd")
    row.duration_sec = _duration(result.get("agent_execution"))
    info = result["agent_info"]
    row.agent_version = info["version"]
    row.model = (info.get("model_info") or {}).get("name", "")
    row.exit_status = _exit_status(result.get("exception_info"))
    return row


def collect_run(run_dir: Path) -> list[Row]:
    """Read every trial of a run, in run order."""
    plan = json.loads((run_dir / "plan.json").read_text())
    rows = []
    for planned in plan["trials"]:
        condition = plan["conditions"][planned["condition"]]
        can_block = condition["hook"] or condition["deny"]
        trial_dir = run_dir / trial_name(planned["id"], run_dir)
        rows.append(collect_trial(planned, can_block, plan["rule"]["prefixes"], trial_dir))
    return rows


def trial_name(trial_id: str, run_dir: Path) -> str:
    """Harbor's name for a trial. The run id keeps the containers of two runs apart."""
    return f"{trial_id}-{run_dir.name}"
