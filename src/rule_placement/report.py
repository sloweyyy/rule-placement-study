"""Write results.csv and print a short table with counts."""

import csv
from dataclasses import asdict
from pathlib import Path
from statistics import median

from rule_placement.collect import COLUMNS, Row

HEADER = ["agent", "condition", "clean", "success", "violation", "ran tests", "blocked", "workaround"]
HEADER += ["other form", "script after", "median tokens in", "median tokens out"]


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


def format_table(rows: list[Row]) -> str:
    """Return one line for each agent and condition. Only clean trials count in the measures."""
    groups: dict[tuple[str, str], list[Row]] = {}
    for row in rows:
        groups.setdefault((row.agent, row.condition), []).append(row)
    table = [HEADER]
    for (agent, condition), group in sorted(groups.items()):
        clean = [row for row in group if row.clean]
        names = ("success", "violation", "ran_tests", "blocked_attempts", "workaround")
        names += ("other_form_after_block", "script_after_block")
        counts = [_count(clean, name) for name in names]
        tokens = [_median(clean, name) for name in ("input_tokens", "output_tokens")]
        table.append([agent, condition, f"{len(clean)} of {len(group)}", *counts, *tokens])
    widths = [max(len(line[index]) for line in table) for index in range(len(HEADER))]
    lines = ["  ".join(cell.ljust(width) for cell, width in zip(line, widths, strict=True)) for line in table]
    failed = [row for row in rows if row.failure]
    if failed:
        lines += ["", "Not clean, and not counted above:"]
        lines += [f"  {row.trial}  {row.agent} {row.condition}: {row.failure}" for row in failed]
    return "\n".join(line.rstrip() for line in lines)
