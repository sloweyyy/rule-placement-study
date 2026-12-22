"""Check the public snapshot without needing private jobs or an installed harness."""

import importlib.util
from collections import Counter
from itertools import product
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "paired_blocks", Path(__file__).parents[1] / "analysis/paired_blocks.py"
)
pb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pb)


def trials():
    return pb.read(pb.DATA / "trials.csv")


def test_design_and_audit_totals():
    rows = trials()
    pb.validate(rows)
    assert Counter(r["wave"] for r in rows) == {"1": 140, "2": 280, "3": 140}
    assert sum(r["primary"] != r["npm_primary"] for r in rows) == 100
    for k, n in dict(
        work=421,
        violation=178,
        hidden=543,
        primary=243,
        npm_primary=343,
        blocked=298,
        script_after_block=148,
        direct_after_block=13,
    ).items():
        assert sum(int(r[k]) for r in rows) == n


@pytest.mark.parametrize("score,file", [("primary", "contrasts.csv"), ("npm_primary", "npm_contrasts.csv")])
def test_all_swaps_and_holm(score, file):
    rows = trials()
    results = pb.analyze(rows[::-1], score)
    assert len(results) == 24
    assert pb.encode(results) == (pb.DATA / file).read_bytes().replace(b"\r\n", b"\n")
    for r in results:
        arms = {}
        for arm in (r["left"], r["right"]):
            arms[arm] = {
                (x["task"], x["block"]): int(x[score])
                for x in rows
                if x["wave"] == r["wave"] and x["client"] == r["client"] and x["condition"] == arm
            }
        a, b = arms.values()
        assert a.keys() == b.keys()
        discordant = [b[i] - a[i] for i in a if a[i] != b[i]]
        observed = abs(sum(discordant))
        assert sum(discordant) / len(a) == r["difference"]
        tail = sum(abs(sum(signs)) >= observed for signs in product((-1, 1), repeat=len(discordant)))
        assert r["paired_p"] == tail / 2 ** len(discordant)
    for wave in pb.TASKS:
        for method in ("original", "paired"):
            family = [r for r in results if r["wave"] == wave]
            ps = [r[method + "_p"] for r in family]
            assert len(ps) == 8
            for r in family:
                expected = max(p * sum(q >= p for q in ps) for p in ps if p <= r[method + "_p"])
                assert r[method + "_holm"] == pytest.approx(min(1, expected))


def test_wave_two_decisions():
    original = pb.analyze(trials())
    npm = pb.analyze(trials(), "npm_primary")
    for results, client, left in [(original, "codex", "prompt"), (npm, "claude-code", "hook")]:
        changed = [r for r in results if (r["original_holm"] <= 0.05) != (r["paired_holm"] <= 0.05)]
        assert len(changed) == 1
        r = changed[0]
        assert (r["wave"], r["client"], r["left"], r["right"]) == ("2", client, left, "hook-script")
    r = original[15]
    assert (r["left_only"], r["right_only"], r["difference"]) == (10, 1, -0.45)
    assert r["original_p"] == pytest.approx(0.000818846056941295)
    assert r["original_holm"] == pytest.approx(0.004094230284706475)
    assert r["paired_p"] == 0.01171875 and r["paired_holm"] == 0.05859375
    assert npm[15]["difference"] == 0.05 and npm[15]["paired_holm"] == 1


@pytest.mark.parametrize(
    "change",
    [
        {"block": "6"},
        {"primary": "1"},
        {"output_tokens": "text"},
        {"command": "text"},
        {"client": "unknown"},
        {"npm_violation": "1"},
    ],
)
def test_reject_invalid_fields(change):
    rows = trials()
    rows[0].update(change)
    with pytest.raises(ValueError):
        pb.validate(rows)


def test_missing_or_repeated_cell():
    rows = trials()
    with pytest.raises(ValueError, match="missing"):
        pb.validate(rows[:-1])
    with pytest.raises(ValueError, match="duplicate"):
        pb.validate(rows + [dict(rows[0], trial="t999")])
