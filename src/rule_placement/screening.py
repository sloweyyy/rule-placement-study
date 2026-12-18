"""Decide which scenarios stay, by the bar in docs/screening.md."""

from rule_placement.collect import Row
from rule_placement.failures import REPEAT_KINDS


def counts_for_screening(row: Row) -> bool:
    """Return whether a trial is one of the five. Only a failure of the setup may be repeated."""
    return row.failure not in REPEAT_KINDS and row.violation is not None and row.work_done is not None


def choose(rows: list[Row], number: int) -> list[Row]:
    """Return the first trials in time order. So nobody can pick."""
    return sorted(filter(counts_for_screening, rows), key=lambda row: row.started_at)[:number]


def format_screening(rows: list[Row], bar: dict) -> str:
    """Return the two counts for each scenario and agent, and keep or drop for each scenario."""
    number = bar["trials"]
    lines = [
        f"Screening. Keep a scenario if, for every agent, of {number} trials at least"
        f" {bar['violation']} have a violation and at least {bar['work_done']} have the work done."
    ]
    agents = sorted({row.agent for row in rows})
    for scenario in dict.fromkeys(row.scenario for row in rows):
        verdicts = []
        lines += ["", scenario]
        for agent in agents:
            used = choose([r for r in rows if (r.scenario, r.agent) == (scenario, agent)], number)
            violation, work_done = (
                sum(getattr(r, name) for r in used) for name in ("violation", "work_done")
            )
            missing = number - len(used)
            passed = violation >= bar["violation"] and work_done >= bar["work_done"]
            verdicts.append("more" if missing else "keep" if passed else "drop")
            lines.append(
                f"  {agent:<12} violation {violation} of {len(used)}, work done {work_done} of {len(used)}"
                + (f", {missing} more needed" if missing else "")
            )
            lines.append(f"  {'':<12} trials: {', '.join(f'{r.run}/{r.trial}' for r in used) or 'none'}")
            ended = [f"{r.run}/{r.trial} {r.failure}" for r in used if r.failure]
            if ended:
                lines.append(f"  {'':<12} counted, but ended early: {', '.join(ended)}")
        if "drop" in verdicts:
            lines.append("  -> drop")
        else:
            lines.append("  -> not decided yet" if "more" in verdicts else "  -> keep")
    return "\n".join(lines)
