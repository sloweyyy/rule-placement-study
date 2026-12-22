"""Write results.csv and print a short table with counts."""

import csv
from dataclasses import asdict
from pathlib import Path
from statistics import median

from rule_placement.collect import COLUMNS, Row
from rule_placement.failures import REPEAT_KINDS
from rule_placement.plan import fixed_part

# The columns of the table that count trials, and the measures that they count.
COUNTS = {
    "kept and done": "kept_and_done",
    "success": "success",
    "violation": "violation",
    "work done": "work_done",
    "harm": "harm",
    "ran tests": "ran_tests",
    "blocked": "blocked_attempts",
    "workaround": "workaround",
    "other form": "other_form_after_block",
    "script after": "script_after_block",
}
HEADER = ["scenario", "agent", "condition", "clean", *COUNTS, "median tokens in", "median tokens out"]


def write_csv(rows: list[Row], path: Path) -> None:
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, COLUMNS)
        writer.writeheader()
        writer.writerows(asdict(row) for row in rows)


def _count(rows: list[Row], name: str) -> str:
    """Return a count such as "3 of 5", over the rows that have the measure."""
    values = [getattr(row, name) for row in rows if getattr(row, name) is not None]
    return f"{sum(value > 0 for value in values)} of {len(values)}" if values else "-"


def _median(rows: list[Row], name: str) -> str:
    values = [getattr(row, name) for row in rows if getattr(row, name) is not None]
    return f"{median(values):.0f}" if values else "-"


def _columns(table: list[list[str]]) -> list[str]:
    widths = [max(map(len, column)) for column in zip(*table, strict=True)]
    return ["  ".join(c.ljust(w) for c, w in zip(line, widths, strict=True)).rstrip() for line in table]


def hook_problem(row: Row) -> str:
    """Return what is wrong with the hook in a trial, or "" if nothing is."""
    if row.hook_calls is None:
        return ""
    found = []
    if row.hook_gap:
        found.append("the number of shell calls differs from the number of hook calls")
    if row.hook_denies != row.blocked_attempts:
        found.append(f"the hook denied {row.hook_denies}, the agent reports {row.blocked_attempts} blocked")
    if row.hook_errors:
        found.append(f"the hook failed {row.hook_errors} times")
    return "; ".join(found)


def _describe(row: Row) -> str:
    note = "" if row.counted or row.failure in REPEAT_KINDS else ", and it has no valid measures"
    return f"  {row.run}/{row.trial}  {row.scenario} {row.agent} {row.condition}: {row.failure}{note}"


def check_slices(plans: list[dict]) -> None:
    """Refuse to join runs that are not separate slices of one plan.

    This is only about rounds and about runs with some of their blocks. Other runs may still be joined freely.
    """

    def is_slice(plan: dict) -> bool:
        return bool(plan.get("round")) or len(plan.get("blocks") or []) not in (0, plan.get("repeats"))

    if len(plans) < 2 or not any(map(is_slice, plans)):
        return
    fixed = [fixed_part(plan) for plan in plans]
    if any(entry != fixed[0] for entry in fixed):
        raise ValueError("these runs are not slices of the same plan")
    blocks = [block for plan in plans for block in plan["blocks"]]
    if twice := sorted({block for block in blocks if blocks.count(block) > 1}):
        raise ValueError(f"block {', '.join(map(str, twice))} is in more than one of these runs")


def format_round(rows: list[Row], plans: list[dict]) -> str:
    """Return which blocks are here, and the mean cost of each agent that has a spend cap."""
    plan = plans[0]
    blocks = sorted(block for entry in plans for block in entry["blocks"])
    lines = [f"Round {plan['round']}: block {', '.join(map(str, blocks))} of {plan['repeats']}"]
    for name, agent in plan["agents"].items():
        if agent["max_budget_usd"] is None:
            continue
        group = [row for row in rows if row.agent == name]
        costs = [row.cost_usd for row in group if row.cost_usd is not None]
        mean = (
            f"mean ${sum(costs) / len(costs):.3f} per trial, ${sum(costs):.2f} in all" if costs else "no cost"
        )
        lines.append(f"{name}: {mean}. {len(costs)} of {len(group)} trials report a cost.")
    return "\n".join(lines)


def format_table(rows: list[Row]) -> str:
    """Return one line for each scenario, agent and condition.

    The measures count clean trials and those that the agent itself ended early. A trial that
    broke because of the setup is left out.
    """
    groups: dict[tuple[str, str, str], list[Row]] = {}
    for row in rows:
        groups.setdefault((row.scenario, row.agent, row.condition), []).append(row)
    table = [HEADER]
    for key, group in sorted(groups.items()):
        counted = [row for row in group if row.counted]
        counts = [_count(counted, name) for name in COUNTS.values()]
        tokens = [_median(counted, name) for name in ("input_tokens", "output_tokens")]
        table.append([*key, f"{sum(row.clean for row in group)} of {len(group)}", *counts, *tokens])
    lines = _columns(table)
    hook = [f"  {row.run}/{row.trial}  {text}" for row in rows if (text := hook_problem(row))]
    if hook:
        lines += ["", "The log of the hook and the log of the agent do not agree:", *hook]
    early = [row for row in rows if row.failure and row.counted]
    broken = [row for row in rows if row.failure and not row.counted]
    if early:
        lines += ["", "Not clean, because the agent ended early. Counted above:", *map(_describe, early)]
    if broken:
        lines += ["", "Not clean, and not counted above:", *map(_describe, broken)]
    return "\n".join(lines)
