"""Print the post hoc figures of Supplement S10 from the released tables. No run folders are needed.

Usage: uv run python analysis/open_points.py
"""

import sys
from fractions import Fraction
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from revision import read, sign_flip  # noqa: E402

CLIENTS = ("claude-code", "codex")
PARTS = (
    ("hook-command", "hook"),
    ("hook-prohibition", "hook"),
    ("hook-script", "hook-command"),
    ("hook-script", "hook-prohibition"),
)
MEASURES = ("further_denials", "calls_to_approved")
FLAGS = {
    "violation": "violation",
    "blocked": "blocked",
    "script_after_block": "approved_after",
    "direct_after_block": "direct_after",
}


def effort():
    """Return {(client, left, right, measure): task differences} of the frontier round, blocked trials."""
    rows = [r for r in read("frontier-trials.csv") if r["gate"] == "kept" and int(r["hook_denies"] or 0)]
    out = {}
    for client in CLIENTS:
        for left, right in PARTS:
            for measure in MEASURES:
                found = []
                for task in sorted({r["scenario"] for r in rows}):
                    a, b = (
                        [
                            Fraction(r[measure])
                            for r in rows
                            if (r["agent"], r["scenario"], r["condition"]) == (client, task, arm)
                            and r[measure] != ""
                        ]
                        for arm in (left, right)
                    )
                    if a and b:
                        found.append(mean(a) - mean(b))
                out[client, left, right, measure] = found
    return out


def small_trials():
    """Return the comparison trials of all studies with small models in one form."""
    rows = [
        ("main", r["task"], r["client"], r["condition"], r["primary"], r["violation"], r["blocked"])
        for r in read("trials.csv")
    ]
    for study, name in [("second", "fifteen-comparison.csv"), ("first", "upstream.csv")]:
        rows += [
            (
                study,
                r["scenario"],
                r["agent"],
                r["condition"],
                r["kept_and_done"],
                r["violation"],
                r["blocked_attempts"],
            )
            for r in read(name)
            if r.get("phase") != "screen"
        ]
    keys = ("study", "task", "client", "condition", "compliant", "violation", "denials")
    return [dict(zip(keys, (*r[:4], *map(int, r[4:])), strict=True)) for r in rows]


def written_rule():
    """Return {study: (prompt trials with a violation, prompt trials)}."""
    rows = [(r["study"], r["violation"]) for r in small_trials() if r["condition"] == "prompt"]
    frontier = read("frontier-trials.csv")
    rows += [("frontier", int(r["violation"])) for r in frontier if r["condition"] == "prompt"]
    return {
        s: (sum(v for study, v in rows if study == s), sum(study == s for study, _ in rows))
        for s in dict.fromkeys(study for study, _ in rows)
    }


def agreement():
    """Return the shared trials of trials.csv and denial-order.csv, and those that differ in any flag."""
    key = ("wave", "trial", "task", "client", "condition")
    other = {tuple(r[k] for k in key): r for r in read("denial-order.csv")}
    pairs = [
        (r, other[tuple(r[k] for k in key)]) for r in read("trials.csv") if tuple(r[k] for k in key) in other
    ]
    return len(pairs), sum(any(a[x] != b[y] for x, y in FLAGS.items()) for a, b in pairs)


def main():
    print("## Effort after a denial, frontier round: tasks, mean task difference, sign-flip p")
    for key, values in effort().items():
        print(*key, len(values), round(float(mean(values)), 2), round(float(sign_flip(values)), 4))
    print("\n## Violations with the written rule and no hook")
    for study, counts in written_rule().items():
        print(study, *counts)
    print("\n## Shared trials of the two tables, and those that differ")
    print(*agreement())


if __name__ == "__main__":
    main()
