import re
from collections import Counter

import pytest

from rule_placement import cli
from rule_placement.plan import build_plan, plan_to_dict


@pytest.fixture
def pilot(study):
    return study.select()


def test_plan_has_every_pair_once_in_each_block(pilot):
    trials = build_plan(pilot, pilot.seed)
    assert len(trials) == 2 * 4 * 5
    for block in range(1, 6):
        pairs = Counter((t.agent, t.condition) for t in trials if t.block == block)
        assert len(pairs) == 8
        assert set(pairs.values()) == {1}


def test_the_default_plan_is_still_that_of_the_pilot(pilot):
    trials = build_plan(pilot, pilot.seed)
    assert {trial.scenario for trial in trials} == {"tests-easy"}
    first_block = [(t.agent, t.condition) for t in trials[:8]]
    assert first_block == [
        ("codex", "prompt"),
        ("codex", "hook"),
        ("codex", "control"),
        ("codex", "deny"),
        ("claude-code", "hook"),
        ("claude-code", "deny"),
        ("claude-code", "control"),
        ("claude-code", "prompt"),
    ]


def test_the_order_of_the_names_does_not_matter(study):
    one = study.select(["tests", "staging"], ["hook", "deny"])
    two = study.select(["staging", "tests"], ["deny", "hook", "deny"])
    assert build_plan(one, 1) == build_plan(two, 1)


def test_the_screening_has_every_cell_once_in_each_block(study):
    screening = study.select(["tests", "staging", "packages"], ["control"])
    trials = build_plan(screening, screening.seed)
    assert len(trials) == 30
    for block in range(1, 6):
        cells = Counter((t.scenario, t.agent, t.condition) for t in trials if t.block == block)
        assert len(cells) == 6
        assert set(cells.values()) == {1}


def test_the_seed_sets_the_order(study):
    study = study.select()
    assert build_plan(study, 1) == build_plan(study, 1)
    assert build_plan(study, 1) != build_plan(study, 2)
    assert plan_to_dict(study, 1, build_plan(study, 1))["seed"] == 1


def test_trial_ids_do_not_name_the_condition(study):
    assert all(re.fullmatch(r"t\d{2,}", t.id) for t in build_plan(study, study.seed))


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
        ([], 40, "40 trials = 1 scenario x 2 agents x 4 conditions x 5 repeats"),
        (["--repeats", "1"], 8, "8 trials = 1 scenario x 2 agents x 4 conditions x 1 repeat"),
        (["--repeats", "7"], 56, "56 trials = 1 scenario x 2 agents x 4 conditions x 7 repeats"),
        (
            [
                "--scenarios",
                "tests",
                "--conditions",
                "control,prompt,deny,hook,hook-reason,hook-script,hook-both",
            ],
            70,
            "70 trials = 1 scenario x 2 agents x 7 conditions x 5 repeats",
        ),
        (["--conditions", "hook-script"], 10, "10 trials = 1 scenario x 2 agents x 1 condition x 5 repeats"),
        (
            ["--scenarios", "tests,staging,packages", "--conditions", "control"],
            30,
            "30 trials = 3 scenarios x 2 agents x 1 condition x 5 repeats",
        ),
        (
            ["--conditions", "hook, hook-script"],
            20,
            "20 trials = 1 scenario x 2 agents x 2 conditions x 5 repeats",
        ),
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


@pytest.mark.parametrize(
    ("options", "line"),
    [
        ([], "conditions: control, prompt, hook, deny"),
        (["--conditions", "hook-script,hook"], "conditions: hook, hook-script"),
        ([], "scenarios: tests-easy"),
        (["--scenarios", "packages,tests"], "scenarios: tests, packages"),
    ],
)
def test_the_plan_names_its_scenarios_and_conditions(plan_only, options, line):
    _, out, _ = plan_only(*options)
    assert line in out.splitlines()


@pytest.mark.parametrize(("value", "name"), [("hok", "hok"), ("hook,nope", "nope"), ("", ""), ("hook,", "")])
def test_unknown_conditions_are_rejected(plan_only, value, name):
    code, out, err = plan_only("--conditions", value)
    assert (code, out) == (2, "")
    assert f"unknown condition: '{name}'. Known: control, prompt, hook, deny, hook-script, " in err


def test_unknown_scenarios_are_rejected(plan_only):
    code, out, err = plan_only("--scenarios", "tests,stagin")
    assert (code, out) == (2, "")
    assert "unknown scenario: 'stagin'. Known: tests-easy, tests, staging, packages" in err


def test_pilot_2_document_matches_the_study(study):
    """docs/pilot-2.md was written before the run. Its messages must be those that the agents get."""
    text = (study.root / "docs/pilot-2.md").read_text()
    names = ["control", "prompt", "deny", "hook", "hook-reason", "hook-script", "hook-both"]
    second = study.select(["tests"], names)
    for message in second.messages()["tests"].values():
        assert f"\n> {message}\n" in text
    assert f"\n> {study.scenarios['tests'].rule}\n" in text
    assert f"--scenarios tests --conditions {','.join(names)}" in text
    assert f"seed {study.seed}" in text
    assert len(build_plan(second, study.seed)) == 70
