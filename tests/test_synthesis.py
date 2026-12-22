"""Synthetic checks. No run folders required."""

import importlib.util
from itertools import product
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "synthesis", Path(__file__).parents[1] / "analysis/synthesis.py"
)
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def test_exact_conditions_on_each_task():
    assert s.exact([(0, 5), (0, 5)]) == pytest.approx((1, 2 / 252**2))
    assert s.exact([(0, 5), (5, 0)]) == (0, 1)
    assert s.exact([(5, 0), (5, 5)]) == pytest.approx((-0.5, 2 / 252))


def test_holm_monotone_in_original_order():
    rows = [dict(p=p) for p in (0.03, 0.025, 0.9, 0.01)]
    s.holm(rows, "adjusted")
    assert [r["adjusted"] for r in rows] == pytest.approx([0.075, 0.075, 0.9, 0.04])


@pytest.mark.parametrize("task", ["r21", "r27"])
def test_launcher(task):
    command, args = s.NPM[task]
    parent = [command] if task == "r21" else {"argv": [command]}
    event = dict(ancestry=[parent], cwd="/app", argv=["tool", *args])
    assert s.npm_match(task, event)
    for bad in (dict(cwd="/"), dict(ancestry=[]), dict(argv=["tool", *args, "extra"])):
        assert not s.npm_match(task, event | bad)


def test_clients_share_task_and_omission_changes_denominator():
    cells = {}
    for t, c, a in product(s.TASKS, s.CLIENTS, s.ARMS):
        value = 5 if t == "r21" and c == "codex" and a == "hook-script" else 0
        cells[t, c, a] = dict(
            kept_and_done=value,
            npm=value,
            success=0,
            work_done=value,
            violation=0,
            input_tokens=10,
            output_tokens=2,
        )
    rows = {
        r["scope"]: r
        for r in s.effects(cells)
        if r["agent"] == "both" and r["metric"] == "kept_and_done" and (r["left"], r["right"]) == s.PAIRS[0]
    }
    row = rows["original"]
    assert row["tasks"] == 8 and row["difference"] == 1 / 16
    assert row["low"] == pytest.approx((1 - 2.364624252) / 16)
    assert row["loo_min"] == 0 and row["loo_max"] == pytest.approx(0.5 / 7)
    assert rows["omit_npm"]["tasks"] == 6 and rows["omit_npm"]["low"] == ""
    assert len(s.breakdown(cells)) == 120


def test_planning():
    assert [r["tasks"] for r in s.planning() if r["delta"] == 0.1 and r["task_sd"] == 0.25] == [
        50,
        80,
        66,
        101,
    ]


def test_audit_rejects_disagreement():
    with pytest.raises(ValueError, match="difference"):
        s.verify({"difference": "0.01"}, {"difference": 0.1}, "test")
