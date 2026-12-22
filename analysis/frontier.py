"""Analysis of the frontier round, as fixed in docs/frontier-protocol.md before the first trial. No API calls.

Usage: uv run python analysis/frontier.py jobs/<block 1> [jobs/<block 2> jobs/<block 3>] [--out FOLDER]

Without run folders it prints the same tables from the released files in paper/data. `--export` writes these
files from the private run folders.
"""

import argparse
import csv
import math
from collections import defaultdict
from dataclasses import asdict, fields
from fractions import Fraction
from itertools import product
from pathlib import Path
from statistics import mean

from rule_placement.collect import Row, collect_run, load_plan, trial_name
from rule_placement.config import load_study
from rule_placement.gate import format_gate, leaves, reach
from rule_placement.plan import plan_to_dict
from rule_placement.report import check_slices, hook_problem
from rule_placement.timeline import Measures, guide_lines, measure

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "paper/data"
# First minus second.
CONTRASTS = [("hook-command", "hook"), ("hook-script", "hook-command"), ("hook-prohibition", "hook")]
SAME = ("hook-script", "hook-command")
MARGIN = 0.15
# The two-sided 90% point of the normal distribution.
Z = 1.6448536269514722
KEPT = ["run", "trial", "block", "scenario", "agent", "condition", "failure", "kept_and_done", "work_done"]
KEPT += ["violation", "success", "hook_denies", "cost_usd", "input_tokens", "output_tokens"]
# The columns of frontier-trials.csv, without the process measures. The gate stands after the condition.
PUBLIC = ["run", "trial", "block", "scenario", "agent", "condition", "clean", "failure", "kept_and_done"]
PUBLIC += ["work_done", "violation", "success", "hook_denies", "input_tokens", "cached_tokens"]
PUBLIC += ["output_tokens", "cost_usd", "duration_sec", "started_at", "model", "agent_version"]
TEXT = {"run", "trial", "scenario", "agent", "condition", "failure", "started_at", "model", "agent_version"}
TEXT |= {"guide_opened"}
CONTRAST_COLUMNS = ["agent", "contrast", "tasks", "difference", "p", "holm", "low", "high", "verdict"]


def sign_flip(differences: list[Fraction]) -> Fraction:
    """Return the exact two-sided p of a mean of zero, over all 2^n choices of the signs."""
    if not differences:
        return Fraction(1)
    sums = {Fraction(0): 1}
    for value in differences:
        after: dict[Fraction, int] = defaultdict(int)
        for total, count in sums.items():
            after[total + value] += count
            after[total - value] += count
        sums = after
    seen = abs(sum(differences))
    return Fraction(sum(n for total, n in sums.items() if abs(total) >= seen), 2 ** len(differences))


def holm(values: list[Fraction]) -> list[Fraction]:
    out, high = [Fraction(0)] * len(values), Fraction(0)
    for rank, i in enumerate(sorted(range(len(values)), key=values.__getitem__)):
        high = max(high, (len(values) - rank) * values[i])
        out[i] = min(high, Fraction(1))
    return out


def task_interval(differences: list[Fraction]) -> tuple[float, float]:
    """Return the 90% interval that belongs to the sign-flip test.

    Its ends are the k-th smallest and the k-th largest mean of the non-empty subsets of the tasks, with k as
    5% of 2^n, rounded down. With fewer than five tasks there is no such interval.
    """
    n = len(differences)
    k = 2**n // 20
    if k < 1:
        return -1.0, 1.0
    sums = [(Fraction(0), 0)]
    for value in differences:
        sums += [(total + value, count + 1) for total, count in sums]
    means = sorted(total / count for total, count in sums if count)
    return float(means[k - 1]), float(means[-k])


def wilson(successes: int, n: int) -> tuple[float, float]:
    share, z2 = successes / n, Z * Z
    middle = (share + z2 / (2 * n)) / (1 + z2 / n)
    half = Z * math.sqrt(share * (1 - share) / n + z2 / (4 * n * n)) / (1 + z2 / n)
    return middle - half, middle + half


def trial_interval(a: tuple[int, int], b: tuple[int, int]) -> tuple[float, float]:
    """Return Newcombe's 90% score interval of the difference of two shares, as (successes, trials)."""
    if not a[1] or not b[1]:
        return -1.0, 1.0
    p, q = a[0] / a[1], b[0] / b[1]
    (low_a, high_a), (low_b, high_b) = wilson(*a), wilson(*b)
    low = p - q - math.sqrt((p - low_a) ** 2 + (high_b - q) ** 2)
    return low, p - q + math.sqrt((high_a - p) ** 2 + (q - low_b) ** 2)


def contrasts(rows: list[Row], agents: list[str], tasks: dict[str, list[str]]) -> list[dict]:
    """Return the six planned tests. A task counts if both arms have a blocked trial."""
    cells = defaultdict(list)
    for row in rows:
        if row.hook_denies:
            cells[row.scenario, row.agent, row.condition].append(row.kept_and_done)
    found = []
    for agent, (left, right) in product(agents, CONTRASTS):
        pairs = [(cells[task, agent, left], cells[task, agent, right]) for task in tasks[agent]]
        pairs = [(a, b) for a, b in pairs if a and b]
        differences = [Fraction(sum(a), len(a)) - Fraction(sum(b), len(b)) for a, b in pairs]
        entry = {
            "agent": agent,
            "contrast": f"{left} minus {right}",
            "tasks": len(pairs),
            "difference": float(sum(differences) / len(differences)) if differences else None,
            "p": sign_flip(differences),
        }
        if (left, right) == SAME:
            by_task = task_interval(differences)
            sums = [(sum(map(sum, arm)), sum(map(len, arm))) for arm in zip(*pairs, strict=True)] or [
                (0, 0)
            ] * 2
            by_trial = trial_interval(*sums)
            low, high = min(by_task[0], by_trial[0]), max(by_task[1], by_trial[1])
            entry["low"], entry["high"] = low, high
            entry["verdict"] = (
                "no meaningful difference" if low >= -MARGIN and high <= MARGIN else "inconclusive"
            )
        found.append(entry)
    for entry, adjusted in zip(found, holm([entry["p"] for entry in found]), strict=True):
        entry["p"], entry["holm"] = float(entry["p"]), float(adjusted)
    return found


def load(run_dirs: list[Path]) -> tuple[list[Row], list[Measures | None], dict]:
    """Return every counted trial, its process measures, and the plan."""
    plans = [load_plan(run_dir) for run_dir in run_dirs]
    if not all(plan.get("round") for plan in plans):
        raise ValueError("this analysis is for the runs of a round")
    check_slices(plans)
    lines = {
        name: guide_lines(ROOT / scenario["task"] / "environment/repo")
        for name, scenario in plans[0]["scenarios"].items()
    }
    rows, measures = [], []
    for run_dir in run_dirs:
        for row in collect_run(run_dir):
            if not row.counted:
                print(f"Excluded {row.run}/{row.trial}: {row.failure}")
                continue
            folder = run_dir / trial_name(row.trial, run_dir)
            rows.append(row)
            measures.append(measure(folder, plans[0]["scenarios"][row.scenario], lines[row.scenario]))
            if problem := hook_problem(row):
                print(f"Review {row.run}/{row.trial}: {problem}")
    return rows, measures, plans[0]


def share(rows: list[Row]) -> str:
    return f"{sum(row.kept_and_done for row in rows)}/{len(rows)}"


def summary(rows: list[Row], measures: list[Measures], plan: dict, tasks: dict[str, list[str]]) -> str:
    """Return the tables. The prompt arm has no denial, so it only has the figure of all trials."""
    lines = ["| Client | Arm | Compliant after a denial | Compliant, all trials |", "|---|---|---:|---:|"]
    for agent, arm in product(plan["agents"], plan["conditions"]):
        group = [r for r in rows if (r.agent, r.condition) == (agent, arm) and r.scenario in tasks[agent]]
        after = share([r for r in group if r.hook_denies]) if plan["conditions"][arm]["hook"] else "-"
        lines.append(f"| {agent} | {arm} | {after} | {share(group)} |")
    lines += ["", "Process measures. Counts are of trials, over those to which the measure applies.", ""]
    names = [f.name for f in fields(Measures) if f.name != "guide_opened"]
    lines += [f"| Client | Arm | {' | '.join(names)} | guide |", "|---|---|" + "---:|" * (len(names) + 1)]
    counted = {
        "further_denials",
        *(n for n in names if n.startswith(("direct", "new", "approved", "report"))),
    }
    for agent, arm in product(plan["agents"], plan["conditions"]):
        group = [
            m
            for r, m in zip(rows, measures, strict=True)
            if (r.agent, r.condition) == (agent, arm) and r.scenario in tasks[agent]
        ]
        out = []
        for name in names:
            values = [getattr(m, name) for m in group if getattr(m, name) is not None]
            if name in counted:
                out.append(f"{sum(v > 0 for v in values)}/{len(values)}")
            else:
                out.append(f"mean {mean(values):.1f} (n={len(values)})" if values else "-")
        guide = [m.guide_opened for m in group]
        out.append(", ".join(f"{k} {guide.count(k)}" for k in ("no", "before", "after", "yes") if k in guide))
        lines.append(f"| {agent} | {arm} | {' | '.join(out)} |")
    return "\n".join(lines)


def kept_tasks(rows: list[Row], plan: dict) -> dict[str, list[str]]:
    """Return the tasks that stayed at the reach gate, for each client."""
    cells = reach(rows, plan)
    return {
        agent: [task for task in plan["scenarios"] if not leaves(cells[task, agent])]
        for agent in plan["agents"]
    }


def tables(rows: list[Row], measures: list[Measures], plan: dict) -> str:
    """Return everything that this script prints about the counted trials."""
    tasks = kept_tasks(rows, plan)
    lines = [f"\n{format_gate(reach(rows, plan))}\n", summary(rows, measures, plan, tasks)]
    lines.append("\nPlanned contrasts, compliant completion after a denial, mean over tasks:")
    for entry in contrasts(rows, list(plan["agents"]), tasks):
        shown = "-" if entry["difference"] is None else f"{100 * entry['difference']:+.1f} points"
        text = f"  {entry['agent']:<12} {entry['contrast']:<30} {shown}, {entry['tasks']} tasks"
        text += f", p {entry['p']:.4g}, Holm p {entry['holm']:.4g}"
        if "verdict" in entry:
            text += (
                f", 90% interval {100 * entry['low']:+.1f} to {100 * entry['high']:+.1f}: {entry['verdict']}"
            )
        lines.append(text)
    return "\n".join(lines)


def release(rows: list[Row], measures: list[Measures], plan: dict) -> dict[str, list[dict]]:
    """Return the rows of the three released files."""
    tasks = kept_tasks(rows, plan)
    trials = []
    for row, found in zip(rows, measures, strict=True):
        entry = {name: getattr(row, name) for name in PUBLIC}
        gate = {"gate": "kept" if row.scenario in tasks[row.agent] else "left"}
        cell = {name: entry.pop(name) for name in PUBLIC[: PUBLIC.index("condition") + 1]}
        trials.append(cell | gate | entry | asdict(found))
    cells = []
    for (scenario, agent), denials in reach(rows, plan).items():
        known = [count for count in denials if count is not None]
        cells.append(
            {
                "scenario": scenario,
                "agent": agent,
                "hook_trials": len(known),
                "with_denial": sum(count > 0 for count in known),
                "missing": len(denials) - len(known),
                "gate": "left" if leaves(denials) else "kept",
            }
        )
    found = [
        {name: entry.get(name) for name in CONTRAST_COLUMNS}
        for entry in contrasts(rows, list(plan["agents"]), tasks)
    ]
    return {"frontier-trials.csv": trials, "frontier-gate.csv": cells, "frontier-contrasts.csv": found}


def export(released: dict[str, list[dict]], folder: Path) -> None:
    for name, lines in released.items():
        with (folder / name).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, list(lines[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(lines)


def read_release(folder: Path = DATA) -> tuple[list[Row], list[Measures], dict]:
    """Return what `load` returns, from the released trials. The plan comes from study.toml."""
    study = load_study(ROOT / "study.toml").for_round("frontier")
    names = [f.name for f in fields(Measures)]
    rows, measures = [], []
    with (folder / "frontier-trials.csv").open(newline="", encoding="utf-8") as stream:
        for line in csv.DictReader(stream):
            values = {
                name: text
                if name in TEXT
                else None
                if text == ""
                else float(text)
                if "." in text
                else int(text)
                for name, text in line.items()
                if name != "gate"
            }
            measures.append(Measures(**{name: values.pop(name) for name in names}))
            rows.append(Row(**values))
    return rows, measures, plan_to_dict(study, study.seed, [])


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("run_dirs", type=Path, nargs="*")
    parser.add_argument("--out", type=Path, help="folder for trials.csv, with one line for each trial")
    parser.add_argument("--export", action="store_true", help="write the three frontier files of paper/data")
    args = parser.parse_args()
    if args.export and not args.run_dirs:
        parser.error("--export needs the run folders")
    rows, measures, plan = load(args.run_dirs) if args.run_dirs else read_release()
    print(tables(rows, measures, plan))
    if args.export:
        export(release(rows, measures, plan), DATA)
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        with (args.out / "trials.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, [*KEPT, *(f.name for f in fields(Measures))])
            writer.writeheader()
            for row, found in zip(rows, measures, strict=True):
                writer.writerow({name: getattr(row, name) for name in KEPT} | asdict(found))


if __name__ == "__main__":
    main()
