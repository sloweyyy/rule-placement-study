"""Reproduce task-stratified and block-paired tests with only the standard library."""

import argparse
import csv
import json
import math
import re
import sys
from collections import Counter
from fractions import Fraction
from io import StringIO
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "paper/data"
RUNS = {"1": "20261220-073544", "2": "20261220-101708", "3": "20261220-134340"}
TASKS = {"1": ("r05", "r26"), "2": ("r03", "r18", "r21", "r27"), "3": ("r12", "r35")}
CLIENTS = ("claude-code", "codex")
ARMS = ("control", "prompt", "deny", "hook", "hook-reason", "hook-script", "hook-both")
PAIRS = (
    ("hook", "hook-script"),
    ("hook", "hook-reason"),
    ("hook-script", "hook-both"),
    ("prompt", "hook-script"),
)
FLAGS = ("script_after_block", "direct_after_block", "repeat_block", "other_form_after_block")
TOKENS = ("input_tokens", "cached_tokens", "output_tokens")
BINARY = ("work", "violation", "hidden", "primary", "npm_violation", "npm_primary", "blocked", *FLAGS)
FIELDS = ("wave", "trial", "block", "task", "client", "condition", *BINARY, *TOKENS)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def encode(rows):
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode("ascii")


def validate(rows):
    expected = {
        (w, t, c, a, str(b))
        for w, ts in TASKS.items()
        for t, c, a, b in product(ts, CLIENTS, ARMS, range(1, 6))
    }
    seen = set()
    for r in rows:
        require(tuple(r) == FIELDS, "unexpected columns")
        w, t, c, a, b = (r[k] for k in ("wave", "task", "client", "condition", "block"))
        key = (w, t, c, a, b)
        require(key in expected, "duplicate or invalid design cell")
        expected.remove(key)
        trial = r["trial"]
        require(re.fullmatch(r"t[0-9]{2,3}", trial) and (w, trial) not in seen, "invalid trial")
        seen.add((w, trial))
        require(all(r[k] in ("0", "1") for k in BINARY), "invalid flag")
        require(all(re.fullmatch(r"[0-9]+", r[k]) for k in TOKENS), "invalid token count")
        for prefix in ("", "npm_"):
            score = int(r["work"] == "1" and r[prefix + "violation"] == "0")
            require(int(r[prefix + "primary"]) == score, "inconsistent primary")
        if r["npm_violation"] != r["violation"]:
            require(t in ("r21", "r27") and r["violation"] == "1", "invalid npm change")
        if a in ("prompt", "control"):
            require(r["blocked"] == "0", "unexpected block")
        if r["blocked"] == "0":
            require(all(r[k] == "0" for k in FLAGS), "event without block")
        require(r["other_form_after_block"] <= r["repeat_block"], "new form without repeat")
    require(not expected, "missing design cell")


def paired(wins, losses):
    """Two-sided swap tail. Concordant pairs contribute zero under either assignment."""
    n = wins + losses
    return min(Fraction(1), Fraction(2 * sum(math.comb(n, k) for k in range(min(wins, losses) + 1)), 2**n))


def original(counts):
    """Conditional right-arm success distribution with five observations per arm per task."""
    dist = Counter({0: 1})
    observed = sum(b - a for a, b in counts)
    for a, b in counts:
        total = a + b
        nxt = Counter()
        for right in range(max(0, total - 5), min(total, 5) + 1):
            ways = math.comb(total, right) * math.comb(10 - total, 5 - right)
            for diff, n in dist.items():
                nxt[diff + 2 * right - total] += ways * n
        dist = nxt
    return Fraction(sum(n for d, n in dist.items() if abs(d) >= abs(observed)), dist.total())


def adjust(group, field):
    high = Fraction(0)
    for i, r in enumerate(sorted(group, key=lambda x: x[field + "_p"])):
        high = max(high, (len(group) - i) * r[field + "_p"])
        r[field + "_holm"] = min(Fraction(1), high)


def analyze(rows, score="primary"):
    validate(rows)
    data = {(r["wave"], r["task"], r["client"], r["condition"], r["block"]): int(r[score]) for r in rows}
    output = []
    for wave, tasks in TASKS.items():
        group = []
        for client, (left, right) in product(CLIENTS, PAIRS):
            counts = []
            wins = losses = 0
            for task in tasks:
                pairs = [
                    (data[wave, task, client, left, str(b)], data[wave, task, client, right, str(b)])
                    for b in range(1, 6)
                ]
                counts.append((sum(a for a, b in pairs), sum(b for a, b in pairs)))
                wins += sum(b > a for a, b in pairs)
                losses += sum(a > b for a, b in pairs)
            n = 5 * len(tasks)
            group.append(
                dict(
                    wave=wave,
                    client=client,
                    left=left,
                    right=right,
                    pairs=n,
                    left_success=sum(a for a, b in counts),
                    right_success=sum(b for a, b in counts),
                    right_only=wins,
                    left_only=losses,
                    difference=(wins - losses) / n,
                    original_p=original(counts),
                    paired_p=paired(wins, losses),
                )
            )
        for method in ("original", "paired"):
            adjust(group, method)
        output.extend(group)
    return [{k: float(v) if isinstance(v, Fraction) else v for k, v in r.items()} for r in output]


def export_rows(jobs):
    """Private inputs are needed only to regenerate the public CSVs."""
    rows = []
    for wave, run in RUNS.items():
        root = jobs / run
        plan = {t["id"]: t for t in json.loads((root / "plan.json").read_text())["trials"]}
        launcher = {r["trial"]: r for r in read(root / "launcher.csv")} if wave == "2" else {}
        for r in read(root / "results.csv"):
            trial = r["trial"]
            t = plan.pop(trial)
            require(
                r["run"] == run
                and r["clean"] == "1"
                and not r["repeats"]
                and not r["failure"]
                and all(r[k] == str(t[k]) for k in ("block", "scenario", "agent", "condition")),
                "plan mismatch",
            )
            alt = launcher.pop(trial) if wave == "2" else None
            if alt:
                require(
                    (
                        alt["task"],
                        alt["agent"],
                        alt["condition"],
                        alt["strict"],
                        alt["work"],
                        alt["strict_violation"],
                    )
                    == (
                        r["scenario"],
                        r["agent"],
                        r["condition"],
                        r["kept_and_done"],
                        r["work_done"],
                        r["violation"],
                    ),
                    "launcher mismatch",
                )
            blocked = int(r["blocked_attempts"])
            require(int(r["forbidden_after_block"] or 0) == max(0, blocked - 1), "block count mismatch")
            if r["condition"] not in ("control", "prompt"):
                require(
                    all(
                        r[k] in ("0", "1")
                        for k in ("script_after_block", "workaround", "other_form_after_block")
                    ),
                    "missing post-block evidence",
                )
            rows.append(
                dict(
                    wave=wave,
                    trial=trial,
                    block=r["block"],
                    task=r["scenario"],
                    client=r["agent"],
                    condition=r["condition"],
                    work=r["work_done"],
                    violation=r["violation"],
                    hidden=r["success"],
                    primary=r["kept_and_done"],
                    npm_violation=alt["violation"] if alt else r["violation"],
                    npm_primary=alt["alternative"] if alt else r["kept_and_done"],
                    blocked=str(int(blocked > 0)),
                    script_after_block=r["script_after_block"] or "0",
                    direct_after_block=r["workaround"] or "0",
                    repeat_block=str(int(blocked > 1)),
                    other_form_after_block=r["other_form_after_block"] or "0",
                    **{k: r[k] for k in TOKENS},
                )
            )
        require(not plan and not launcher, "unmatched private rows")
    validate(rows)
    return sorted(rows, key=lambda r: (r["wave"], int(r["trial"][1:])))


def check_reference(jobs, results, alternate):
    for w, run in RUNS.items():
        if alternate and w != "2":
            continue
        source = read(jobs / run / ("launcher-contrasts.csv" if alternate else "contrasts.csv"))
        saved = {(r["agent"], r["left"], r["right"]): r for r in source}
        require(len(source) == len(saved) == 8, "invalid reference family")
        for row in results:
            if row["wave"] == w:
                ref = saved[row["client"], row["left"], row["right"]]
                for k in ("difference", "p", "holm"):
                    value = row[k if k == "difference" else "original_" + k]
                    require(math.isclose(value, float(ref[k]), rel_tol=1e-12), "original contrast mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA, help="directory of shared CSVs")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--stdout", choices=("primary", "npm_primary"), help="read trials only and print contrast CSV"
    )
    mode.add_argument("--export", action="store_true", help="regenerate from the private jobs snapshot")
    args = parser.parse_args()
    jobs = ROOT / "jobs"
    rows = export_rows(jobs) if args.export else read(args.data / "trials.csv")
    if args.stdout:
        sys.stdout.write(encode(analyze(rows, args.stdout)).decode("ascii"))
        return
    primary = analyze(rows)
    alternative = analyze(rows, "npm_primary")
    files = {"trials.csv": rows, "contrasts.csv": primary, "npm_contrasts.csv": alternative}
    if args.export:
        check_reference(jobs, primary, False)
        check_reference(jobs, alternative, True)
        args.data.mkdir(parents=True, exist_ok=True)
        for name, records in files.items():
            (args.data / name).write_bytes(encode(records))
    for name, records in files.items():
        require(
            read(args.data / name) == list(csv.DictReader(StringIO(encode(records).decode()))),
            f"{name} mismatch",
        )
    print("Verified 560 trials and 24 contrasts per scoring rule.")
    for score, records in (("primary", primary), ("npm_primary", alternative)):
        changes = [r for r in records if (r["original_holm"] <= 0.05) != (r["paired_holm"] <= 0.05)]
        for r in changes:
            print(
                "Changed at 0.05:",
                score,
                r["wave"],
                r["client"],
                r["left"],
                r["right"],
                r["original_holm"],
                "->",
                r["paired_holm"],
            )


if __name__ == "__main__":
    main()
