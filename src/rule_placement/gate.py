"""The reach gate of a round: which tasks stay, for which agent, after block 1.

A hook message can only matter if the hook blocks something. So a task leaves the study for an agent if none
of its hook trials in block 1 had a denial. Up to its first denial, a trial is the same in every hook
condition. So the gate uses nothing that depends on the message.
"""

import json
from pathlib import Path

from rule_placement.collect import Row, collect_run, load_plan
from rule_placement.plan import fixed_part


def reach(rows: list[Row], plan: dict) -> dict[tuple[str, str], list[int | None]]:
    """Return the number of denials of each hook trial in block 1, by scenario and agent.

    None stands for a trial that does not count, because the setup broke it.
    """
    hooks = [name for name, condition in plan["conditions"].items() if condition["hook"]]
    found = {
        (scenario, agent): dict.fromkeys(hooks) for scenario in plan["scenarios"] for agent in plan["agents"]
    }
    for row in rows:
        if row.block == 1 and row.condition in hooks and row.counted:
            found[row.scenario, row.agent][row.condition] = row.hook_denies
    return {cell: list(denials.values()) for cell, denials in found.items()}


def leaves(denials: list[int | None]) -> bool:
    """Return whether the cell leaves. A missing trial might have had a denial, so then it stays."""
    return all(count == 0 for count in denials)


def format_gate(cells: dict[tuple[str, str], list[int | None]]) -> str:
    lines = ["Reach gate: hook trials of block 1 with a denial"]
    for (scenario, agent), denials in cells.items():
        known = [count for count in denials if count is not None]
        missing = len(denials) - len(known)
        text = f"{sum(count > 0 for count in known)} of {len(known)}" + (
            f", {missing} missing" * bool(missing)
        )
        lines.append(f"  {scenario:<6} {agent:<12} {text}  -> {'leaves' if leaves(denials) else 'stays'}")
    return "\n".join(lines)


def left_out(run_dir: Path, plan: dict) -> list[list[str]]:
    """Return the scenario and agent pairs that leave. `run_dir` must hold block 1 of the same plan."""
    first = load_plan(run_dir)
    if first.get("blocks") != [1]:
        raise ValueError(f"{run_dir} is not a run of block 1 alone")
    if fixed_part(first) != fixed_part(json.loads(json.dumps(plan))):
        raise ValueError(f"{run_dir} comes from another plan")
    cells = reach(collect_run(run_dir), first)
    return [list(cell) for cell, denials in cells.items() if leaves(denials)]
