"""Small exact cases for the two-task report."""

import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("pair", Path(__file__).parents[1] / "analysis/pair.py")
pair = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pair)


def test_extreme_difference_preserves_task_totals():
    effect, p = pair.exact([(0, 5, 5, 5), (0, 5, 5, 5)])
    assert effect == 1
    assert p == pytest.approx(2 / (252 * 252))


def test_opposite_task_effects_cancel():
    assert pair.exact([(0, 5, 4, 5), (5, 5, 1, 5)]) == (0, 1)


def test_fisher_single_task():
    assert pair.exact([(0, 5, 4, 5)]) == pytest.approx((0.8, 2 / 42))


def test_uneven_samples_give_each_task_half_the_weight():
    effect, _ = pair.exact([(0, 4, 5, 5), (4, 4, 5, 5)])
    assert effect == 0.5


def test_holm_preserves_input_order_and_ties():
    assert pair.holm([0.4, 0.01, 0.01, 0.8, 0.012]) == pytest.approx([0.8, 0.05, 0.05, 0.8, 0.05])
