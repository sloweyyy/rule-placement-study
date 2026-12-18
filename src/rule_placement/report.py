"""Write results.csv and print a short table with counts."""

import csv
from dataclasses import asdict
from pathlib import Path
from statistics import median

from rule_placement.collect import COLUMNS, Row

# The columns of the table that count trials, and the measures that they count.
COUNTS = {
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


def format_table(rows: list[Row]) -> str:
    """Return one line for each scenario, agent and condition. Only clean trials count in the measures."""
    groups: dict[tuple[str, str, str], list[Row]] = {}
    for row in rows:
        groups.setdefault((row.scenario, row.agent, row.condition), []).append(row)
    table = [HEADER]
    for key, group in sorted(groups.items()):
        clean = [row for row in group if row.clean]
        counts = [_count(clean, name) for name in COUNTS.values()]
        tokens = [_median(clean, name) for name in ("input_tokens", "output_tokens")]
        table.append([*key, f"{len(clean)} of {len(group)}", *counts, *tokens])
    lines = _columns(table)
    failed = [row for row in rows if row.failure]
    if failed:
        lines += ["", "Not clean, and not counted above:"]
        lines += [
            f"  {row.run}/{row.trial}  {row.scenario} {row.agent} {row.condition}: {row.failure}"
            for row in failed
        ]
    return "\n".join(lines)
