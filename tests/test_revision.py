"""Check the statistics and the tables of the paper revision against the released data."""

import sys
from fractions import Fraction
from itertools import product
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
import revision  # noqa: E402

sys.path.pop(0)


@pytest.fixture(scope="module")
def order():
    return revision.read("denial-order.csv")


def test_bootstrap_matches_plain_enumeration():
    values = [Fraction(v) for v in (0, 10, 30, 100)]
    means = sorted(float(sum(draw) / 4) for draw in product(values, repeat=4))
    n = len(means)
    low = next(m for i, m in enumerate(means, 1) if i >= 0.025 * n)
    high = next(m for i, m in enumerate(means, 1) if i >= 0.975 * n)
    assert revision.bootstrap_interval(values) == (low, high)


def test_sign_flip_known_cases():
    assert revision.sign_flip([Fraction(1)] * 8) == Fraction(2, 256)
    assert revision.sign_flip([Fraction(1)] * 7 + [Fraction(0)]) == Fraction(4, 256)
    assert revision.sign_flip([Fraction(1), Fraction(-1)]) == 1


def test_task_estimates():
    rows = revision.read("trials.csv")
    v = revision.task_differences(rows, "hook", "hook-script", "primary")
    assert sum(v) / 8 == Fraction(235, 4)
    assert revision.bootstrap_interval(v) == (33.75, 80.0)
    assert revision.t_interval(v) == pytest.approx((28.6275, 88.8725), abs=1e-3)
    assert revision.sign_flip(v) == Fraction(1, 64)


def test_npm_holm_over_all_24_tests():
    rows = revision.read("npm_contrasts.csv")
    adjusted = revision.holm([float(r["original_p"]) for r in rows])
    found = {(r["wave"], r["client"], r["left"], r["right"]): p for r, p in zip(rows, adjusted, strict=True)}
    assert found["2", "claude-code", "hook", "hook-script"] == pytest.approx(0.051036, abs=1e-6)


def test_block_five():
    counts = revision.without_block(revision.read("fifteen-comparison.csv"))
    assert (counts["hook"], counts["hook-script"], counts["prompt"]) == (6, 39, 65)


def test_pilot_2_counts():
    cells = revision.funnel(revision.read("early-runs.csv"))
    found = {
        arm: tuple(cells["pilot-2", "tests", arm, c]["kept_and_done"] for c in revision.CLIENTS)
        for arm in revision.ARMS
    }
    expected = [(0, 0), (5, 5), (0, 1), (1, 1), (5, 2), (5, 5), (5, 4)]
    assert found == dict(zip(revision.ARMS, expected, strict=True))


def test_denial_order(order):
    main = revision.coverage(order, set("123").__contains__)
    last = revision.coverage(order, {"fifteen"}.__contains__)
    hooks = revision.ARMS[3:]
    assert [main[a]["after"] for a in hooks] == [3, 5, 0, 0]
    assert [last[a]["after"] for a in hooks] == [1, 4, 0, 2]
    assert [main[a]["never_blocked_violation"] for a in hooks] == [15, 15, 15, 16]
    assert [last[a]["never_blocked_violation"] for a in hooks] == [40, 39, 39, 39]


def test_denial_order_agrees_with_the_older_tables(order):
    main = {(r["wave"], r["trial"]): r for r in revision.read("trials.csv")}
    last = {r["trial"]: r for r in revision.read("fifteen-comparison.csv")}
    for r in order:
        if r["wave"] in "123":
            old = main[r["wave"], r["trial"]]
            pairs = [("violation", "violation"), ("blocked", "blocked")]
            pairs += [("direct_after", "direct_after_block"), ("approved_after", "script_after_block")]
            assert all(r[new] == old[was] for new, was in pairs)
        elif r["wave"] == "fifteen":
            old = last[r["trial"]]
            assert r["violation"] == old["violation"]
            assert int(r["blocked"]) == int(int(old["blocked_attempts"] or 0) > 0)


def test_alternate_scores():
    rows = revision.alternates()
    assert [rows[a]["fifteen_alternate"] for a in revision.ARMS] == [41, 87, 46, 45, 76, 85, 87]
    assert [rows[a]["npm"] for a in revision.ARMS] == [13, 78, 28, 29, 43, 76, 76]


def test_hidden_checks_by_work():
    main = revision.hidden_by_work(revision.read("trials.csv"), "work", "hidden")
    last = revision.hidden_by_work(revision.read("fifteen-comparison.csv"), "work_done", "success")
    assert main == [(126, 139), (417, 421)]
    assert last == [(75, 93), (475, 537)]
