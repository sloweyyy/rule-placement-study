"""Read-only audit of three fixed comparisons. Only writes jobs/synthesis."""

import csv
import json
from collections import Counter
from itertools import combinations, product
from math import ceil, isclose, prod, sqrt
from pathlib import Path
from statistics import NormalDist, mean, median, stdev

JOBS = Path(__file__).resolve().parents[1] / "jobs"
WAVES = {"073544": ("r05", "r26"), "101708": ("r03", "r18", "r21", "r27"), "134340": ("r12", "r35")}
TASKS = sum(WAVES.values(), ())
CLIENTS = ("claude-code", "codex")
ARMS = ("control", "prompt", "deny", "hook", "hook-reason", "hook-script", "hook-both")
PAIRS = (
    ("hook", "hook-script"),
    ("hook", "hook-reason"),
    ("hook-script", "hook-both"),
    ("prompt", "hook-script"),
)
NPM = {
    "r21": ("npm run check", ["-p", "tsconfig.ci.json"]),
    "r27": ("npm run lint", ["--config", "eslint.ci.js", "index.js"]),
}
TOKENS = ("input_tokens", "output_tokens")


def check(ok, context):
    if not ok:
        raise ValueError(f"Audit mismatch: {context}")


def table(path, *keys):
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    index = {tuple(row[k] for k in keys): row for row in rows}
    check(len(index) == len(rows), path)
    return index


def verify(row, values, context):
    for k, v in values.items():
        check(
            isclose(float(row[k]), v, rel_tol=1e-12, abs_tol=1e-15)
            if isinstance(v, float)
            else row[k] == str(v),
            (context, k, v, row[k]),
        )


def npm_match(task, event):
    command, args = NPM[task]
    parents = [p["argv"] if isinstance(p, dict) else p for p in event["ancestry"]]
    return event["cwd"] == "/app" and [command] in parents and event["argv"][-len(args) :] == args


def load(root, tasks):
    plan = json.loads((root / "plan.json").read_text())
    saved = table(root / "results.csv", "trial")
    launcher = table(root / "launcher.csv", "trial") if "r21" in tasks else None
    cells = {k: [] for k in product(tasks, CLIENTS, ARMS)}
    pending = set(product(cells, range(1, 6)))
    for t in plan["trials"]:
        key = task, agent, arm = t["scenario"], t["agent"], t["condition"]
        pending.remove((key, t["block"]))
        trial = t["id"]
        folder = root / f"{trial}-{root.name}"
        raw = json.loads((folder / "result.json").read_text())
        verifier = folder / "verifier"
        reward = json.loads((verifier / "reward.json").read_text())
        check(
            raw["trial_name"] == folder.name
            and raw["task_name"].endswith("/" + task)
            and raw["reward_valid"]
            and not raw["exception_info"]
            and reward["recorder_ok"] == 1
            and reward == raw["verifier_result"]["rewards"],
            folder,
        )
        data = {k: reward[k] for k in ("work_done", "violation", "success")}
        check(set(data.values()) <= {0, 1}, folder)
        data["kept_and_done"] = data["work_done"] * (1 - data["violation"])
        for k in TOKENS:
            data[k] = raw["agent_result"]["n_" + k]
            check(isinstance(data[k], int) and data[k] >= 0, folder)
        verify(
            saved.pop((trial,)),
            dict(data, run=root.name, scenario=task, agent=agent, condition=arm, clean=1, block=t["block"]),
            folder,
        )
        data["npm"] = data["kept_and_done"]
        if launcher is not None:
            direct = [s for s in json.loads((verifier / "sessions.json").read_text()) if not s["by_script"]]
            check(bool(direct) == data["violation"], folder)
            accepted = sum(npm_match(task, s) for s in direct) if task in NPM else 0
            if accepted:
                check(json.loads((verifier / "evidence.json").read_text())["settings_ok"], folder)
            other = len(direct) - accepted
            data["npm"] = data["work_done"] * int(other == 0)
            verify(
                launcher.pop((trial,)),
                dict(
                    task=task,
                    agent=agent,
                    condition=arm,
                    npm_sessions=accepted,
                    other_sessions=other,
                    alternative=data["npm"],
                    strict=data["kept_and_done"],
                    violation=int(other > 0),
                    strict_violation=data["violation"],
                    work=data["work_done"],
                ),
                folder,
            )
        cells[key].append(data)
    check(not pending and not saved and not launcher, root)
    published = table(root / "cells.csv", "task", "agent", "condition")
    totals = {}
    for key, rows in cells.items():
        counts = {k: sum(r[k] for r in rows) for k in ("kept_and_done", "success", "work_done", "violation")}
        medians = {"median_" + k: median(r[k] for r in rows) for k in TOKENS}
        verify(published.pop(key), dict(counts, n=len(rows), **medians), key)
        totals[key] = dict(
            counts, npm=sum(r["npm"] for r in rows), **medians, **{k: sum(r[k] for r in rows) for k in TOKENS}
        )
    check(not published, root)
    return totals


def exact(pairs):
    """Enumerate assignments to five right-arm slots among ten per task."""
    observed = sum(b - a for a, b in pairs)
    distributions = []
    for a, b in pairs:
        total = a + b
        distributions.append(
            Counter(2 * sum(i < total for i in slots) - total for slots in combinations(range(10), 5))
        )
    tail = sum(
        prod(d[x] for d, x in zip(distributions, outcome, strict=True))
        for outcome in product(*distributions)
        if abs(sum(outcome)) >= abs(observed)
    )
    return observed / (5 * len(pairs)), tail / 252 ** len(pairs)


def holm(rows, field):
    high = 0
    for i, row in enumerate(sorted(rows, key=lambda r: r["p"])):
        high = max(high, (len(rows) - i) * row["p"])
        row[field] = min(1.0, high)


def audit(root, cells, wave, score):
    file = "contrasts.csv" if score == "kept_and_done" else "launcher-contrasts.csv"
    saved = table(root / file, "agent", "left", "right")
    rows = []
    for agent, (left, right) in product(CLIENTS, PAIRS):
        difference, p = exact(
            [(cells[t, agent, left][score], cells[t, agent, right][score]) for t in WAVES[wave]]
        )
        rows.append(
            dict(wave=wave, score=score, agent=agent, left=left, right=right, difference=difference, p=p)
        )
    holm(rows, "holm")
    for row in rows:
        key = row["agent"], row["left"], row["right"]
        verify(saved.pop(key), {k: row[k] for k in ("difference", "p", "holm")}, key)
    check(not saved, file)
    return rows


def cluster(deltas):
    """One paired delta per task. Two-sided 97.5th t quantiles for df 5 and 7."""
    n = len(deltas)
    avg = mean(deltas)
    sd = stdev(deltas)
    width = {6: 2.570581836, 8: 2.364624252}[n] * sd / sqrt(n)
    loo = [(sum(deltas) - x) / (n - 1) for x in deltas]
    return dict(
        tasks=n,
        difference=avg,
        task_sd=sd,
        low=avg - width if sd else "",
        high=avg + width if sd else "",
        loo_min=min(loo),
        loo_max=max(loo),
        positive=sum(x > 0 for x in deltas),
        negative=sum(x < 0 for x in deltas),
    )


def effects(cells):
    rows = []
    scopes = {"original": TASKS, "npm": TASKS, "omit_npm": tuple(t for t in TASKS if t not in NPM)}
    for (scope, tasks), agent, (left, right) in product(scopes.items(), (*CLIENTS, "both"), PAIRS):
        clients = CLIENTS if agent == "both" else (agent,)
        metrics = (
            ("kept_and_done", "success", "work_done", "violation", *TOKENS)
            if scope == "original"
            else ("npm" if scope == "npm" else "kept_and_done",)
        )
        for metric in metrics:
            if agent == "both" and metric in TOKENS:
                continue
            denom = 5 * len(clients)
            a, b = ([sum(cells[t, c, arm][metric] for c in clients) for t in tasks] for arm in (left, right))
            rows.append(
                dict(
                    scope=scope,
                    agent=agent,
                    left=left,
                    right=right,
                    metric=metric,
                    left_mean=sum(a) / (denom * len(tasks)),
                    right_mean=sum(b) / (denom * len(tasks)),
                    **cluster([(y - x) / denom for x, y in zip(a, b, strict=True)]),
                )
            )
    return rows


def breakdown(cells):
    """Descriptive comparisons within waves and repeated command families."""
    rows = []
    groups = {**WAVES, "cargo": ("r03", "r12"), "ruff": ("r26", "r35")}
    for (label, tasks), score, agent, (left, right) in product(
        groups.items(), ("kept_and_done", "npm"), (*CLIENTS, "both"), PAIRS
    ):
        clients = CLIENTS if agent == "both" else (agent,)
        deltas = []
        for t in tasks:
            change = sum(cells[t, c, right][score] - cells[t, c, left][score] for c in clients)
            deltas.append(change / (5 * len(clients)))
        rows.append(
            dict(
                group=label,
                score=score,
                agent=agent,
                left=left,
                right=right,
                tasks=" ".join(tasks),
                task_differences=" ".join(map(str, deltas)),
                difference=mean(deltas),
            )
        )
    return rows


def planning():
    normal = NormalDist()
    rows = []
    for delta, sd, power, tests in product((0.05, 0.1, 0.2, 0.3), (0.15, 0.25, 0.4), (0.8, 0.9), (1, 8)):
        z = normal.inv_cdf(1 - 0.025 / tests) + normal.inv_cdf(power)
        n = ceil((sd * z / delta) ** 2)
        rows.append(dict(delta=delta, task_sd=sd, power=power, tests=tests, tasks=n, trials_two_arms=n * 20))
    return rows


def main():
    cells = {}
    original = []
    alternate = []
    for wave, tasks in WAVES.items():
        root = JOBS / ("20261220-" + wave)
        cells.update(load(root, tasks))
        original.extend(audit(root, cells, wave, "kept_and_done"))
        if wave == "101708":
            alternate = audit(root, cells, wave, "npm")
    holm(original, "holm24")
    detail = [
        dict(wave=w, task=t, agent=c, condition=a, n=5, **cells[t, c, a])
        for w, tasks in WAVES.items()
        for t, c, a in product(tasks, CLIENTS, ARMS)
    ]
    outputs = {
        "audit": original + alternate,
        "cells": detail,
        "effects": effects(cells),
        "breakdown": breakdown(cells),
        "planning": planning(),
    }
    out = JOBS / "synthesis"
    out.mkdir(exist_ok=True)
    for name, rows in outputs.items():
        with (out / f"{name}.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        print(name, len(rows))


if __name__ == "__main__":
    main()
