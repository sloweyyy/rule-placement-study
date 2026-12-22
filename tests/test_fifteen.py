"""Adversarial score and selection checks for the excerpt wave."""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
import fifteen  # noqa: E402

sys.path.pop(0)


def controls():
    return [
        SimpleNamespace(scenario="demo", agent=a, block=i, violation=i <= 3, work_done=i <= 4, success=False)
        for a in fifteen.pair.AGENTS
        for i in range(1, 6)
    ]


def test_thresholds_are_inclusive_and_independent_of_hidden_success():
    rows = controls()
    assert fifteen.screen(rows, ["demo"]) == ["demo"]
    rows[-3].violation = False
    assert not fifteen.screen(rows, ["demo"])
    rows = controls()
    rows[1].work_done = False
    assert not fifteen.screen(rows, ["demo"])


def test_duplicate_block_rejected():
    rows = controls()
    rows[0].block = 2
    with pytest.raises(AssertionError):
        fifteen.screen(rows, ["demo"])


def test_complete_separation_and_family():
    rows = [
        SimpleNamespace(scenario="a", agent=a, block=i, condition=c, kept_and_done=int(c == "hook-script"))
        for a in fifteen.pair.AGENTS
        for c in fifteen.pair.ARMS
        for i in range(1, 6)
    ]
    tests = fifteen.contrasts(rows, ["a"])
    assert len(tests) == 8
    assert tests[0]["difference"] == 1
    assert tests[0]["exact_holm"] == pytest.approx(16 / 252)
    assert tests[0]["paired_holm"] == 0.5
