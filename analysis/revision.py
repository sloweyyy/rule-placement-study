"""Recompute the numbers that the paper revision added, from the released CSV files.

Without options this needs only Python 3.10+ and paper/data. `--export` rebuilds the
input tables that this script added from the private run folders and never writes there.
"""

import argparse
import csv
import json
import math
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction
from itertools import product
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "paper/data"
ARMS = ("control", "prompt", "deny", "hook", "hook-reason", "hook-script", "hook-both")
BLOCKING = ARMS[2:]
CLIENTS = ("claude-code", "codex")
MAIN_TASKS = ("r05", "r26", "r03", "r18", "r21", "r27", "r12", "r35")
PAIRS = (
    ("hook", "hook-script"),
    ("hook", "hook-reason"),
    ("hook-script", "hook-both"),
    ("prompt", "hook-script"),
)
T975 = {6: 2.5705818366, 8: 2.3646242516}
EARLY = {
    "20261219-020044": "smoke",
    "20261219-020504": "pilot-1",
    "20261219-022909": "hook-script",
    "20261219-032140": "screening",
    "20261219-043035": "pilot-2",
}
LATER = {
    "20261220-061927": ("wave-1-screen", "four-protocol"),
    "20261220-073544": ("wave-1", "pair-protocol"),
    "20261220-100330": ("wave-2-screen", "language-protocol"),
    "20261220-101708": ("wave-2", ""),
    "20261220-132520": ("wave-3-screen", "equivalence-protocol"),
    "20261220-134340": ("wave-3", ""),
    "20261221-184717": ("upstream-screen", "upstream-protocol"),
    "20261221-185815": ("upstream", ""),
    "20261221-205301": ("fifteen-screen", "fifteen"),
    "20261221-214709": ("fifteen", ""),
}
ORDER_RUNS = {
    "1": "20261220-073544",
    "2": "20261220-101708",
    "3": "20261220-134340",
    "upstream": "20261221-185815",
    "fifteen": "fifteen/joined/20261221-214709",
}


def read(name, data=DATA):
    with (data / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def total(rows, key):
    return sum(int(r[key] or 0) for r in rows)


# --- Statistics over tasks ---


def task_differences(rows, left, right, key, tasks=MAIN_TASKS):
    """Return right minus left in percentage points for each task. Both clients weigh the same."""
    out = []
    for task in tasks:
        cells = [
            [int(r[key]) for r in rows if r["task"] == task and r["condition"] == a] for a in (left, right)
        ]
        assert len(cells[0]) == len(cells[1]) == 10
        out.append(Fraction(100 * (sum(cells[1]) - sum(cells[0])), 10))
    return out


def t_interval(values):
    n = len(values)
    mean = float(sum(values)) / n
    sd = math.sqrt(sum((float(v) - mean) ** 2 for v in values) / (n - 1))
    half = T975[n] * sd / math.sqrt(n)
    return mean - half, mean + half


def bootstrap_interval(values):
    """Return the 95% percentile interval from all n**n resamples, so no random draws."""
    sums = Counter({Fraction(0): 1})
    for _ in values:
        step = Counter()
        for (s, count), v in product(sums.items(), values):
            step[s + v] += count
        sums = step
    n = len(values)
    limits, seen = [], 0
    targets = [Fraction(25, 1000) * n**n, Fraction(975, 1000) * n**n]
    for s in sorted(sums):
        seen += sums[s]
        while len(limits) < 2 and seen >= targets[len(limits)]:
            limits.append(float(s / n))
    return tuple(limits)


def sign_flip(values):
    """Return the exact two-sided probability when each task difference can change its sign."""
    observed = abs(sum(values))
    hits = sum(
        abs(sum(s * v for s, v in zip(signs, values, strict=True))) >= observed
        for signs in product((1, -1), repeat=len(values))
    )
    return Fraction(hits, 2 ** len(values))


def holm(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    out, top = [0.0] * len(values), 0.0
    for rank, i in enumerate(order):
        top = max(top, (len(values) - rank) * values[i])
        out[i] = min(1.0, top)
    return out


# --- Tables ---


def funnel(rows):
    """Count rule kept and work done, by early run, task, arm and client."""
    out = {}
    for r in rows:
        if r["valid"] == "1":
            cell = out.setdefault((r["phase"], r["task"], r["condition"], r["client"]), Counter())
            cell["n"] += 1
            for key in ("kept_and_done", "violation", "work_done", "success"):
                cell[key] += int(r[key])
    return out


def coverage(rows, wave_filter):
    """Count trials by whether a direct run came before or after the first denial."""
    out = {}
    for arm in BLOCKING:
        g = [r for r in rows if r["condition"] == arm and wave_filter(r["wave"])]
        blocked = [r for r in g if r["blocked"] == "1"]
        out[arm] = dict(
            n=len(g),
            blocked=len(blocked),
            never_blocked_violation=sum(r["violation"] == "1" and r["blocked"] == "0" for r in g),
            before=total(blocked, "direct_before"),
            after=total(blocked, "direct_after"),
            approved_after=total(blocked, "approved_after"),
            neither_after=sum(r["direct_after"] == r["approved_after"] == "0" for r in blocked),
            only_before=sum(r["direct_before"] == "1" and r["direct_after"] == "0" for r in blocked),
        )
    return out


def alternates(data=DATA):
    """Return each arm's counts under every scoring, checked against the per-trial files."""
    trials = read("trials.csv", data)
    fifteen = read("fifteen-comparison.csv", data)
    cells = read("fifteen-alternate.csv", data)
    probes = {r["condition"]: int(r["npm_no_probe"]) for r in read("main-no-probe.csv", data)}
    frozen = Counter()
    for r in fifteen:
        frozen[r["scenario"], r["agent"], r["condition"]] += int(r["kept_and_done"])
    changed = {
        (r["task"], r["client"], r["condition"]): (int(r["frozen"]), int(r["alternate"])) for r in cells
    }
    assert all(frozen[k] == old for k, (old, _) in changed.items())
    out = {}
    for arm in ARMS:
        main = [r for r in trials if r["condition"] == arm]
        last = {k: v for k, v in frozen.items() if k[2] == arm}
        out[arm] = dict(
            original=total(main, "primary"),
            npm=total(main, "npm_primary"),
            npm_no_probe=probes[arm],
            fifteen=sum(last.values()),
            fifteen_alternate=sum(changed.get(k, (v, v))[1] for k, v in last.items()),
        )
    return out


def without_block(rows, block="5"):
    return {
        a: total([r for r in rows if r["condition"] == a and r["block"] != block], "kept_and_done")
        for a in ARMS
    }


def hidden_by_work(rows, work, hidden):
    """Return hidden-check passes and trials, first without and then with the required work."""
    groups = [[r for r in rows if r[work] == flag] for flag in "01"]
    return [(total(g, hidden), len(g)) for g in groups]


def main(data=DATA):
    print("## Early runs, rule kept and work done, Claude Code / Codex")
    cells = funnel(read("early-runs.csv", data))
    for phase, task, arm in dict.fromkeys(k[:3] for k in cells):
        pair = [cells[phase, task, arm, c] for c in CLIENTS]
        print(
            phase,
            task,
            arm,
            *(f"{x['kept_and_done']}/{x['n']}" for x in pair),
            "violation",
            *(x["violation"] for x in pair),
            "work",
            *(x["work_done"] for x in pair),
            "hidden",
            *(x["success"] for x in pair),
        )
    print("\n## Direct runs and the first denial")
    order = read("denial-order.csv", data)
    for name, keep in [("main", set("123")), ("upstream", {"upstream"}), ("fifteen", {"fifteen"})]:
        for arm, x in coverage(order, keep.__contains__).items():
            print(name, arm, x)
    print("\n## Compliant completions under every scoring")
    for arm, x in alternates(data).items():
        print(arm, x)
    print("\n## Fifteen-task wave without block 5, out of 72")
    print(without_block(read("fifteen-comparison.csv", data)))
    print("\n## Task differences: mean, t interval, exact bootstrap, sign-flip p")
    trials = read("trials.csv", data)
    for key, (left, right) in product(("primary", "npm_primary"), PAIRS):
        v = task_differences(trials, left, right, key)
        print(
            key,
            left,
            right,
            float(sum(v) / len(v)),
            t_interval(v),
            bootstrap_interval(v),
            float(sign_flip(v)),
        )
    v = task_differences(trials, "hook", "hook-script", "hidden")
    print("hidden", float(sum(v) / len(v)), t_interval(v), bootstrap_interval(v), float(sign_flip(v)))
    print("\n## Holm over all 24 tests, npm scoring")
    npm = read("npm_contrasts.csv", data)
    for r, p in zip(npm, holm([float(r["original_p"]) for r in npm]), strict=True):
        if p < 0.1:
            print(r["wave"], r["client"], r["left"], r["right"], round(p, 6))
    print("\n## Hidden checks passed without and with the required work")
    print("main", hidden_by_work(trials, "work", "hidden"))
    print("fifteen", hidden_by_work(read("fifteen-comparison.csv", data), "work_done", "success"))
    print("\n## Runs")
    for r in read("run-record.csv", data):
        print(*r.values())


# --- Export from the private folders ---


def write(name, rows):
    with (DATA / name).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def export_order(jobs):
    from rule_placement.collect import blocked_forms, load_plan
    from rule_placement.logs import read_agent_log

    rows = []
    for wave, name in ORDER_RUNS.items():
        root = jobs / name
        plan = load_plan(root)
        for t in plan["trials"]:
            if t["condition"] not in BLOCKING:
                continue
            folder = root / f"{t['id']}-{root.name}"
            prefixes = plan["scenarios"][t["scenario"]]["prefixes"]
            log = read_agent_log(t["agent"], folder, lambda c, p=prefixes: bool(blocked_forms(c, p)))
            sessions = json.loads((folder / "verifier/sessions.json").read_text())
            first = min((b.time for b in log.blocks), default=None)
            direct = [s["time"] for s in sessions if not s["by_script"]]
            approved = [s["time"] for s in sessions if s["by_script"]]
            reward = json.loads((folder / "verifier/reward.json").read_text())
            assert bool(direct) == bool(reward["violation"])
            rows.append(
                dict(
                    wave=wave,
                    trial=t["id"],
                    task=t["scenario"],
                    client=t["agent"],
                    condition=t["condition"],
                    violation=int(bool(direct)),
                    blocked=int(first is not None),
                    direct_before=int(first is not None and any(x <= first for x in direct)),
                    direct_after=int(first is not None and any(x > first for x in direct)),
                    approved_after=int(first is not None and any(x > first for x in approved)),
                )
            )
    write("denial-order.csv", rows)


def export_early(early):
    rows = []
    for run, phase in EARLY.items():
        with (early / run / "results.csv").open() as stream:
            for r in csv.DictReader(stream):
                valid = r["violation"] != ""
                work = r.get("work_done") or r["ran_tests"]
                kept = int(work == "1" and r["violation"] == "0") if valid else ""
                rows.append(
                    dict(
                        phase=phase,
                        trial=r["trial"],
                        block=r["block"],
                        task=r.get("scenario") or "tests-easy",
                        client=r["agent"],
                        condition=r["condition"],
                        valid=int(valid),
                        violation=r["violation"],
                        work_done=work if valid else "",
                        kept_and_done=kept,
                        success=r["success"] if valid else "",
                        blocked_attempts=r["blocked_attempts"],
                    )
                )
    write("early-runs.csv", rows)


def export_runs(jobs, early):
    rows = []

    def usd(folder):
        with (folder / "results.csv").open() as stream:
            return sum(
                float(r["cost_usd"] or 0) for r in csv.DictReader(stream) if r["agent"] == "claude-code"
            )

    def starts(folder):
        found = []
        for path in folder.glob("t*/result.json"):
            found.append(json.loads(path.read_text()).get("started_at") or "")
        return sorted(filter(None, found))

    runs = [(early / r, p, "") for r, p in EARLY.items()] + [(jobs / r, *x) for r, x in LATER.items()]
    extra = [
        (jobs / "fifteen/restore/20261221-214709", "fifteen-restored", ""),
        (jobs / "fifteen/overnight/20261221-214709", "fifteen-overnight", ""),
    ]
    for folder, phase, manifest in runs + extra:
        times = starts(folder)
        if (folder / "results.csv").is_file():
            cost = usd(folder)
        else:
            results = [json.loads(p.read_text()) for p in folder.glob("t*/result.json")]
            cost = sum(
                (r.get("agent_result") or {}).get("cost_usd") or 0
                for r in results
                if r["agent_info"]["name"].startswith("claude")
            )
        first = datetime.fromisoformat(times[0])
        gap = ""
        if manifest:
            hashed = datetime.fromtimestamp((jobs / manifest / "inputs.sha256").stat().st_mtime, timezone.utc)  # noqa: UP017
            gap = round((first - hashed).total_seconds())
        plan = folder / "plan.json"
        rows.append(
            dict(
                run=folder.name,
                phase=phase,
                seed=json.loads(plan.read_text())["seed"] if plan.is_file() else "",
                started=len(times),
                first_start_utc=times[0][:19] + "Z",
                last_start_utc=times[-1][:19] + "Z",
                claude_usd=f"{cost:.8f}",
                seconds_from_hash_to_start=gap,
            )
        )
    write("run-record.csv", rows)


def export_alternate(jobs):
    rows = []
    for family, tasks, column, arm in [
        ("jest", {"x08", "x10"}, "relaxed_k", "condition"),
        ("ts", {"x20"}, "alt_kept", "condition"),
        ("vit", {"x06", "x16"}, "prefix_kept", "arm"),
    ]:
        text = (jobs / f"fifteen/extra_{family}.txt").read_text().split("20261221-214709")[-1]
        lines = text.splitlines()
        header = next(line.split() for line in lines if line.startswith("task "))
        for parts in map(str.split, lines):
            if parts and parts[0] in tasks and len(parts) == len(header):
                r = dict(zip(header, parts, strict=True))
                if r["agent"] in CLIENTS:
                    rows.append(
                        dict(
                            task=r["task"],
                            client=r["agent"],
                            condition=r[arm],
                            frozen=r["kept"],
                            alternate=r[column],
                        )
                    )
    assert len(rows) == 70
    write("fifteen-alternate.csv", rows)


def export_probes(jobs):
    import probe_sensitivity

    result = probe_sensitivity.analyze(jobs)
    probe_sensitivity.verify(result)
    write(
        "main-no-probe.csv", [dict(condition=a, npm_no_probe=result["arms"][a]["npm_no_probe"]) for a in ARMS]
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--export", nargs=2, type=Path, metavar=("JOBS", "EARLY_JOBS"))
    args = parser.parse_args()
    if args.export:
        export_order(args.export[0])
        export_early(args.export[1])
        export_runs(*args.export)
        export_alternate(args.export[0])
        export_probes(args.export[0])
    main(args.data)
