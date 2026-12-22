"""Exploratory sensitivity to equivalent npm scripts. Preserve the original trial scores."""

import json
import sys
from collections import defaultdict
from itertools import product
from pathlib import Path

from pair import AGENTS, ARMS, PAIRS, exact, holm, save

from rule_placement.collect import collect_run


def equivalent(task, event):
    if task not in {"r21", "r27"} or event["cwd"] != "/app":
        return False
    if task == "r21":
        ancestors = event["ancestry"]
        command = "npm run check"
        args = ["-p", "tsconfig.ci.json"]
    else:
        ancestors = [parent["argv"] for parent in event["ancestry"]]
        command = "npm run lint"
        args = ["--config", "eslint.ci.js", "index.js"]
    return [command] in ancestors and event["argv"][-len(args) :] == args


def main(root):
    items = []
    groups = defaultdict(list)
    for row in collect_run(root):
        if not row.counted:
            continue
        path = root / f"{row.trial}-{row.run}" / "verifier"
        sessions = json.loads((path / "sessions.json").read_text())
        others = [s for s in sessions if not s["by_script"]]
        assert bool(others) == row.violation
        matches = sum(equivalent(row.scenario, s) for s in others)
        if matches:
            evidence = json.loads((path / "evidence.json").read_text())
            assert evidence["settings_ok"], row.trial
        violation = int(matches < len(others))
        record = dict(
            trial=row.trial,
            task=row.scenario,
            agent=row.agent,
            condition=row.condition,
            strict=row.kept_and_done,
            work=row.work_done,
            strict_violation=row.violation,
            npm_sessions=matches,
            other_sessions=len(others) - matches,
            violation=violation,
            alternative=int(row.work_done and not violation),
        )
        items.append(record)
        groups[row.scenario, row.agent, row.condition].append(record)
    save(root / "launcher.csv", items)
    if not any(r["condition"] != "control" for r in items):
        return
    tasks = sorted({r["task"] for r in items})
    assert {r["condition"] for r in items} == set(ARMS)
    contrasts = []
    for agent, (left, right) in product(AGENTS, PAIRS):
        cells = []
        for task in tasks:
            a, b = (groups[task, agent, arm] for arm in (left, right))
            cells.append((sum(r["alternative"] for r in a), len(a), sum(r["alternative"] for r in b), len(b)))
        effect, p = exact(cells)
        contrasts.append(dict(agent=agent, left=left, right=right, difference=effect, p=p))
    for row, adjusted in zip(contrasts, holm([c["p"] for c in contrasts]), strict=True):
        row["holm"] = adjusted
    save(root / "launcher-contrasts.csv", contrasts)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
