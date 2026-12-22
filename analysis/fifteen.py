"""Evidence audit and aggregate results for the fifteen-repository follow-up."""

import argparse
import csv
import json
from collections import Counter
from itertools import product
from pathlib import Path
from types import SimpleNamespace

import pair
from paired_blocks import adjust, original, paired

from rule_placement.collect import collect_run, load_plan

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "jobs/fifteen"
REUSED = {"x01", "x04", "x07"}
FIELDS = (
    "trial",
    "block",
    "scenario",
    "agent",
    "condition",
    "kept_and_done",
    "violation",
    "work_done",
    "success",
    "blocked_attempts",
    "script_after_block",
    "input_tokens",
    "cached_tokens",
    "output_tokens",
)


def offline(key):
    folders = sorted((ROOT / "jobs/harbor-four" / key).glob("t*"))
    assert len(folders) == 7, key
    for n, folder in enumerate(folders, 1):
        assert folder.name == f"t{n:02d}-{key}"
        v = folder / "verifier"
        reward = json.loads((v / "reward.json").read_text())
        row = SimpleNamespace(scenario=key, hook_calls=None, **reward)
        row.kept_and_done = int(row.work_done and not row.violation)
        assert not pair.audit(row, folder), folder
        if n == 7:
            events = json.loads((v / "sessions.json").read_text())
            assert any(not e["by_script"] for e in events) and events[-1]["by_script"], folder
    print(key, "seven reconstructed outcomes")


def screen(rows, tasks):
    retained = []
    for task in tasks:
        ok = True
        for agent in pair.AGENTS:
            grp = [r for r in rows if (r.scenario, r.agent) == (task, agent)]
            assert len(grp) == 5 and {r.block for r in grp} == set(range(1, 6))
            v, w, h = (sum(getattr(r, key) for r in grp) for key in ("violation", "work_done", "success"))
            print(task, agent, v, w, h)
            ok &= v >= 3 and w >= 4
        if ok:
            retained.append(task)
    return retained


def contrasts(rows, tasks):
    cells = {(r.scenario, r.agent, r.condition, r.block): r.kept_and_done for r in rows}
    tests = []
    for agent, (a, b) in product(pair.AGENTS, pair.PAIRS):
        signs = Counter()
        counts = []
        for t in tasks:
            pairs = [(cells[t, agent, a, i], cells[t, agent, b, i]) for i in range(1, 6)]
            signs.update(y - x for x, y in pairs)
            counts.append(tuple(map(sum, zip(*pairs, strict=True))))
        tests.append(
            dict(
                agent=agent,
                left=a,
                right=b,
                difference=(signs[1] - signs[-1]) / (5 * len(tasks)),
                exact_p=original(counts),
                paired_p=paired(signs[1], signs[-1]),
            )
        )
    for field in ("exact", "paired"):
        adjust(tests, field)
    return [{k: float(v) if k.endswith(("_p", "_holm")) else v for k, v in t.items()} for t in tests]


def audit_live(root, stage):
    plan = load_plan(root)
    is_screen = stage == "screen"
    tasks = json.loads((WORK / ("registered.json" if is_screen else "eligible.json")).read_text())
    arms = ["control"] if is_screen else pair.ARMS
    assert plan["seed"] == (20261227 if is_screen else 20261228)
    assert set(plan["scenarios"]) == set(tasks) and set(plan["conditions"]) == set(arms)
    raw = collect_run(root)
    rows = []
    for row in raw:
        if not row.counted:
            print("Excluded", row.trial, row.failure)
            continue
        issue = pair.audit(row, root / f"{row.trial}-{root.name}")
        if issue or row.failure:
            print("Review", row.trial, issue, row.failure)
        rows.append(row)
    expected = Counter(product(tasks, pair.AGENTS, arms, range(1, 6)))
    assert Counter((r.scenario, r.agent, r.condition, r.block) for r in rows) == expected
    print(
        stage,
        len(rows),
        "of",
        len(raw),
        "Claude USD",
        sum(r.cost_usd or 0 for r in raw if r.agent == "claude-code"),
    )
    pair.save(WORK / f"{stage}.csv", [{k: getattr(r, k) for k in FIELDS} for r in rows])
    if is_screen:
        selected = screen(rows, tasks)
        print("Qualified", selected)
        (WORK / "eligible.json").write_text(json.dumps(selected))
    else:
        pair.main(root)
        table = contrasts(rows, tasks)
        with (root / "contrasts.csv").open() as f:
            for c, t in zip(csv.DictReader(f), table, strict=True):
                for key, field in [("difference", "difference"), ("p", "exact_p"), ("holm", "exact_holm")]:
                    assert abs(float(c[key]) - t[field]) < 1e-10
        pair.save(WORK / "contrasts.csv", table)
        for subset in [set(tasks), set(tasks) - REUSED, set(tasks) & REUSED]:
            print(sorted(subset))
            for arm in arms:
                g = [r for r in rows if r.scenario in subset and r.condition == arm]
                print(
                    arm,
                    len(g),
                    *[
                        sum(getattr(r, k) for r in g)
                        for k in ("kept_and_done", "work_done", "violation", "success")
                    ],
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["offline", "screen", "comparison"])
    parser.add_argument("inputs", nargs="+")
    args = parser.parse_args()
    if args.stage == "offline":
        for scenario in args.inputs:
            offline(scenario)
    else:
        audit_live(Path(args.inputs[0]), args.stage)
