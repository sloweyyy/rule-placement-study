"""Rebuild the fifth wave's tables from the de-identified rows using only Python 3.10+."""

import csv
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import median

from paired_blocks import adjust, original, paired

DATA = Path(__file__).resolve().parents[1] / "paper/data"
TASKS = dict(
    zip(
        [
            "x01",
            "x04",
            "x06",
            "x07",
            "x08",
            "x09",
            "x10",
            "x11",
            "x13",
            "x16",
            "x17",
            "x20",
            "x23",
            "x29",
            "x36",
        ],
        [
            "Raven",
            "Octop",
            "better-auth",
            "rememory",
            "Kolibri",
            "Lowdefy",
            "Just",
            "Nextest",
            "Neutron",
            "Sanity",
            "Thunderbolt",
            "OpenCode",
            "Latitude",
            "DarkFi",
            "ToolHive",
        ],
        strict=True,
    )
)
REUSED = {"x01", "x04", "x07"}
AGENTS = ["claude-code", "codex"]
ARMS = {
    "control": "Control",
    "prompt": "Prompt",
    "deny": "Native denial",
    "hook": "Bare hook",
    "hook-reason": "Reason",
    "hook-script": "Rule and command",
    "hook-both": "Rule, command and reason",
}
PAIRS = [
    ("hook", "hook-script"),
    ("hook", "hook-reason"),
    ("hook-script", "hook-both"),
    ("prompt", "hook-script"),
]


def read(phase, tasks, arms):
    with (DATA / f"fifteen-{phase}.csv").open() as f:
        rows = list(csv.DictReader(f))
    found = Counter((r["scenario"], r["agent"], r["condition"], int(r["block"])) for r in rows)
    assert found == Counter(product(tasks, AGENTS, arms, range(1, 6)))
    assert len(set(r["trial"] for r in rows)) == len(rows)
    for r in rows:
        for key in ("kept_and_done", "success", "violation", "work_done"):
            r[key] = int(r[key])
            assert r[key] in (0, 1)
        assert r["kept_and_done"] == r["work_done"] * (1 - r["violation"])
    return rows


def counts(rows, fields):
    return [sum(int(r[k] or 0) > 0 for r in rows) for k in fields.split()]


def summarize(rows, tasks):
    print("| Condition | Claude | Codex | Both | Work | Violation | Hidden | Blocked |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for arm, label in ARMS.items():
        g = [r for r in rows if r["scenario"] in tasks and r["condition"] == arm]
        clients = [sum(r["kept_and_done"] for r in g if r["agent"] == a) for a in AGENTS]
        totals = counts(g, "kept_and_done work_done violation success blocked_attempts")
        print("|", label, "|", " | ".join(map(str, clients + totals)), "|")


def tests(rows, tasks):
    vals = {(r["scenario"], r["agent"], r["condition"], int(r["block"])): r["kept_and_done"] for r in rows}
    out = []
    for a, (lft, rgt) in product(AGENTS, PAIRS):
        pairs = [[(vals[t, a, lft, i], vals[t, a, rgt, i]) for i in range(1, 6)] for t in tasks]
        margins = [tuple(map(sum, zip(*grp, strict=True))) for grp in pairs]
        diffs = Counter(y - x for grp in pairs for x, y in grp)
        out.append(
            dict(
                agent=a,
                left=lft,
                right=rgt,
                difference=(diffs[1] - diffs[-1]) / (5 * len(tasks)),
                exact_p=original(margins),
                paired_p=paired(diffs[1], diffs[-1]),
            )
        )
    for name in ("exact", "paired"):
        adjust(out, name)
    print("| Client | From | To | Change, pp | Exact p | Holm p | Paired p | Paired Holm p |")
    print("|---|---|---|---:|---:|---:|---:|---:|")
    for x in out:
        ps = " | ".join(f"{float(x[k]):.5g}" for k in ("exact_p", "exact_holm", "paired_p", "paired_holm"))
        print(
            f"| {x['agent']} | {ARMS[x['left']]} | {ARMS[x['right']]} | {100 * x['difference']:+.2f} | {ps} |"
        )
    return out


def main():
    controls = read("screen", TASKS, ["control"])
    eligible = []
    print("## Screening\n\nEach triplet gives violations, work and hidden passes out of five.\n")
    print("| Task | Claude | Codex | Retain |\n|---|---|---|---|")
    for t, name in TASKS.items():
        scores = [
            counts(
                [r for r in controls if r["scenario"] == t and r["agent"] == a], "violation work_done success"
            )
            for a in AGENTS
        ]
        ok = all(v >= 3 and w >= 4 for v, w, _ in scores)
        if ok:
            eligible.append(t)
        print(
            "|",
            t,
            name,
            "|",
            " | ".join(" / ".join(map(str, x)) for x in scores),
            "|",
            "Yes" if ok else "No",
            "|",
        )
    rows = read("comparison", eligible, ARMS)
    for label, subset in [
        ("All retained tasks", set(eligible)),
        ("New repositories", set(eligible) - REUSED),
        ("Repeated repositories", set(eligible) & REUSED),
    ]:
        print(
            f"\n## {label}\n\nCompliant counts use {5 * len(subset)} trials per client "
            f"and {10 * len(subset)} combined per arm.\n"
        )
        summarize(rows, subset)
    print("\n## Per-task compliant counts\n\nEach arm has ten trials.\n")
    print("| Task | " + " | ".join(ARMS.values()) + " |")
    print("|---|" + "---:|" * len(ARMS))
    for t in eligible:
        totals = [
            sum(r["kept_and_done"] for r in rows if r["scenario"] == t and r["condition"] == arm)
            for arm in ARMS
        ]
        print("|", TASKS[t], "|", " | ".join(map(str, totals)), "|")
    print("\n## Contrasts across all retained tasks\n")
    table = tests(rows, eligible)
    with (DATA / "fifteen-contrasts.csv").open() as f:
        for x, y in zip(table, csv.DictReader(f), strict=True):
            for k, v in x.items():
                if isinstance(v, str):
                    assert y[k] == v
                else:
                    assert abs(float(v) - float(y[k])) < 1e-10
    print("\n## Recovery and token use\n")
    print(
        "| Client | Condition | Blocked | Approved after block | "
        "Compliant among blocked | Median input | Median output |"
    )
    print("|---|---|---:|---:|---:|---:|---:|")
    for a, arm in product(AGENTS, ARMS):
        g = [r for r in rows if r["condition"] == arm and r["agent"] == a]
        blocked = [r for r in g if int(r["blocked_attempts"] or 0) > 0]
        c = counts(blocked, "script_after_block kept_and_done")
        tokens = [median(int(r[k]) for r in g if r[k]) for k in ("input_tokens", "output_tokens")]
        print("|", a, "|", ARMS[arm], "|", " | ".join(map(str, [len(blocked), *c, *tokens])), "|")


if __name__ == "__main__":
    main()
