import re
from collections import Counter

import pytest

from rule_placement import cli
from rule_placement.plan import build_plan, plan_to_dict


def test_plan_has_every_pair_once_in_each_block(study):
    trials = build_plan(study, study.seed)
    assert len(trials) == 2 * 4 * 5
    for block in range(1, 6):
        pairs = Counter((t.agent, t.condition) for t in trials if t.block == block)
        assert len(pairs) == 8
        assert set(pairs.values()) == {1}


def test_the_seed_sets_the_order(study):
    assert build_plan(study, 1) == build_plan(study, 1)
    assert build_plan(study, 1) != build_plan(study, 2)
    assert plan_to_dict(study, 1, build_plan(study, 1))["seed"] == 1


def test_trial_ids_do_not_name_the_condition(study):
    assert all(re.fullmatch(r"t\d\d", t.id) for t in build_plan(study, study.seed))


@pytest.fixture
def plan_only(study, monkeypatch, capsys):
    """Call `rps run` without --go. Any try to start a process fails the test."""

    def refuse(*args, **kwargs):
        raise AssertionError("a process was started")

    monkeypatch.setattr("subprocess.run", refuse)
    monkeypatch.setattr("subprocess.Popen", refuse)
    monkeypatch.setattr(cli, "run_plan", refuse)

    def call(*options: str) -> tuple[int, str, str]:
        monkeypatch.setattr("sys.argv", ["rps", "--study", str(study.root / "study.toml"), "run", *options])
        with pytest.raises(SystemExit) as stop:
            cli.main()
        return stop.value.code, *capsys.readouterr()

    return call


@pytest.mark.parametrize(
    ("options", "count", "head"),
    [
        ([], 40, "40 trials = 2 agents x 4 conditions x 5 repeats"),
        (["--repeats", "1"], 8, "8 trials = 2 agents x 4 conditions x 1 repeat"),
        (["--repeats", "7"], 56, "56 trials = 2 agents x 4 conditions x 7 repeats"),
    ],
)
def test_run_without_go_starts_nothing(plan_only, options, count, head):
    code, out, _ = plan_only(*options)
    assert code == 0
    assert out.splitlines()[0] == head
    assert len(re.findall(r"^t\d\d  block \d", out, re.MULTILINE)) == count
    assert "Nothing was started." in out


@pytest.mark.parametrize("value", ["0", "-1", "1.5", "many"])
def test_repeats_must_be_a_whole_number_from_one(plan_only, value):
    code, out, err = plan_only("--repeats", value)
    assert (code, out) == (2, "")
    assert "argument --repeats" in err
