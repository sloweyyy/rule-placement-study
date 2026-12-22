import dataclasses
import json
import shutil
import subprocess
import tomllib
from pathlib import Path

import pytest
import toml
from harbor.agents.installed.claude_code import ClaudeCode
from harbor.agents.installed.codex import Codex
from harbor.models.trial.config import TrialConfig

from rule_placement import cli, runner
from rule_placement.collect import Row, collect_run
from rule_placement.plan import build_plan
from rule_placement.stub.check import CLAUDE_RUN, CODEX_RUN
from rule_placement.variants import build_variant

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def variants(study, tmp_path):
    """Build one scenario into a temporary root, so that the paths stay relative to it."""
    return {
        (a.name, c.name): build_variant(study, study.scenarios["packages"], a, c, tmp_path / "build")
        for a in study.agents.values()
        for c in study.conditions.values()
        if study.supports(study.scenarios["packages"], c)
    }


@pytest.fixture
def study_copy(study, tmp_path):
    """A study whose build/ and jobs/ are in a temporary directory."""
    for name in ("conditions", "tasks"):
        shutil.copytree(study.root / name, tmp_path / name)
    return dataclasses.replace(study, root=tmp_path)


def test_no_host_secret_or_base_url_reaches_a_trial(monkeypatch):
    for name in ("ANTHROPIC_BASE_URL", "ANTHROPIC_AUTH_TOKEN", "CLAUDE_CODE_OAUTH_TOKEN", "OPENAI_API_KEY"):
        monkeypatch.setenv(name, "from-the-host")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "from-the-host")
    claude, codex = runner.trial_env("claude-code", "from-dotenv"), runner.trial_env("codex", "from-dotenv")
    assert "from-the-host" not in {*claude.values(), *codex.values()}
    assert claude["ANTHROPIC_API_KEY"] == "from-dotenv"
    assert "CODEX_FORCE_AUTH_JSON" not in claude
    assert codex["CODEX_FORCE_AUTH_JSON"] == "1"
    assert "ANTHROPIC_API_KEY" not in codex
    assert claude["HARBOR_TELEMETRY"] == codex["HARBOR_TELEMETRY"] == "off"


def test_harbor_accepts_every_trial_config(variants, tmp_path):
    for variant in variants.values():
        agent = runner.agent_config(variant, tmp_path)
        config = runner.trial_config(variant.task_dir, agent, "t01-x", tmp_path / "jobs/x", tmp_path)
        parsed = TrialConfig.model_validate(config)
        assert parsed.agent.extra_allowed_hosts == variant.agent.allowed_hosts
        assert str(tmp_path) not in str(config)


def test_conditions_differ_only_in_their_files(variants, tmp_path):
    for agent in ("claude-code", "codex"):
        configs = [runner.agent_config(v, tmp_path) for (a, _), v in variants.items() if a == agent]
        for config in configs:
            del config["kwargs"]["config"]
        assert all(config == configs[0] for config in configs)


def make_harbor_agent(cls, variant, root, logs):
    config = runner.agent_config(variant, root)
    kwargs = {**config["kwargs"], "config": variant.config_file}
    return cls(logs_dir=logs, model_name=config["model_name"], **kwargs)


def test_harbor_passes_the_claude_options(variants, tmp_path):
    agent = make_harbor_agent(ClaudeCode, variants["claude-code", "deny"], tmp_path, tmp_path)
    flags = agent.build_cli_flags()
    assert "--max-budget-usd 0.50" in flags
    assert "--permission-mode=bypassPermissions" in flags
    assert "--permission-mode=bypassPermissions" in CLAUDE_RUN


def test_harbor_passes_the_codex_hook(variants, tmp_path):
    """Harbor reads config.toml and writes it again. The hook must survive that."""
    variant = variants["codex", "hook"]
    agent = make_harbor_agent(Codex, variant, tmp_path, tmp_path)
    written = tomllib.loads(toml.dumps(agent._build_effective_config()))
    assert written["hooks"] == tomllib.loads(variant.config_file.read_text())["hooks"]
    assert "--dangerously-bypass-hook-trust" in agent.build_cli_flags()
    assert "--dangerously-bypass-hook-trust" in CODEX_RUN


@pytest.mark.parametrize(("failure", "started"), [("sign_in", 1), ("billing", 1), ("timeout", 40)])
def test_run_stops_early_when_nothing_can_work(study_copy, monkeypatch, capsys, failure, started):
    study = dataclasses.replace(study_copy.select(), concurrency=1)
    calls = []
    monkeypatch.setattr(runner, "preflight", lambda *args: None)
    monkeypatch.setattr(runner, "read_api_key", lambda *args: "x")
    monkeypatch.setattr(runner, "harbor_trial", lambda config, *args: calls.append(config))
    monkeypatch.setattr(
        runner,
        "collect_trial",
        lambda planned, *args: Row("run", clean=0, failure=failure, trial=planned["id"], **cell(planned)),
    )
    run_dir = study.root / "jobs/run"
    finished = runner.run_plan(study, 1, build_plan(study, 1), run_dir)
    assert len(calls) == started
    assert finished == (started == 40)
    out = capsys.readouterr().out
    assert ("Stopping early" in out) == (started == 1)
    if failure == "sign_in" and calls[0]["agent"]["name"] == "codex":
        assert "Sign in to Codex on the host again" in out


def test_options_reach_the_run_and_its_plan_file(study_copy, monkeypatch):
    shutil.copy(ROOT / "study.toml", study_copy.root)
    calls = []
    monkeypatch.setattr(runner, "preflight", lambda *args: None)
    monkeypatch.setattr(runner, "read_api_key", lambda *args: "x")
    monkeypatch.setattr(runner, "harbor_trial", lambda config, *args: calls.append(config))
    options = ["--study", str(study_copy.root / "study.toml"), "run", "--go"]
    options += ["--repeats", "1", "--conditions", "hook,hook-script", "--scenarios", "tests,staging"]
    monkeypatch.setattr("sys.argv", ["rps", *options])
    with pytest.raises(SystemExit):
        cli.main()
    (plan_file,) = study_copy.root.glob("jobs/*/plan.json")
    plan = json.loads(plan_file.read_text())
    assert plan["repeats"] == 1
    assert len(plan["trials"]) == len(calls) == 8
    assert {trial["scenario"] for trial in plan["trials"]} == set(plan["scenarios"]) == {"tests", "staging"}
    assert plan["scenarios"]["staging"]["rule"] == study_copy.scenarios["staging"].rule
    assert plan["screening"] == {"trials": 5, "violation": 3, "work_done": 4}
    assert {trial["condition"] for trial in plan["trials"]} == {"hook", "hook-script"}
    messages = {name: condition["block_message"] for name, condition in plan["conditions"].items()}
    assert plan["messages"]["tests"]["hook-script"].endswith(study_copy.scenarios["tests"].rule)
    assert messages == {
        "hook": "Blocked by project policy.",
        "hook-script": "Blocked by project policy. {rule}",
    }


def cell(planned: dict) -> dict:
    return {name: planned[name] for name in ("block", "scenario", "agent", "condition")}


@pytest.fixture
def fake_run(study_copy, monkeypatch):
    """Run the first trials of a plan with made-up failures. `fails` maps a trial id to its failure."""

    def run(fails: dict[str, str], count: int = 4) -> tuple[bool, list[str], dict]:
        study = dataclasses.replace(study_copy.select(["tests"], ["control", "hook"]), concurrency=1)
        started = []

        def collect(planned, *args):
            failure = fails.get(planned["id"], "")
            return Row("run", clean=0, failure=failure, trial=planned["id"], **cell(planned))

        monkeypatch.setattr(runner, "preflight", lambda *args: None)
        monkeypatch.setattr(runner, "read_api_key", lambda *args: "x")
        monkeypatch.setattr(
            runner, "harbor_trial", lambda config, *args: started.append(config["trial_name"])
        )
        monkeypatch.setattr(runner, "collect_trial", collect)
        run_dir = study.root / "jobs/run"
        finished = runner.run_plan(study, 1, build_plan(study, 1)[:count], run_dir)
        plan = json.loads((run_dir / "plan.json").read_text())
        return finished, [name.partition("-")[0] for name in started], plan

    return run


def test_a_broken_setup_is_repeated_once_at_the_end(fake_run):
    finished, started, plan = fake_run({"t02": "no_result", "t03": "setup", "t05": "setup"})
    assert finished
    assert started == ["t01", "t02", "t03", "t04", "t05", "t06"]
    first, second = plan["repeated_trials"]
    assert (first["id"], first["repeats"], second["id"], second["repeats"]) == ("t05", "t02", "t06", "t03")
    assert cell(first) == cell(plan["trials"][1])
    assert len(plan["trials"]) == 4


@pytest.mark.parametrize("failure", ["budget", "timeout", "agent_error", "model", ""])
def test_an_outcome_of_the_agent_is_never_repeated(fake_run, failure):
    _, started, plan = fake_run({"t01": failure, "t04": failure})
    assert len(started) == 4
    assert "repeated_trials" not in plan


def test_nothing_is_repeated_after_an_early_stop(fake_run):
    finished, started, plan = fake_run({"t01": "setup", "t02": "sign_in"})
    assert not finished
    assert started == ["t01", "t02"]
    assert "repeated_trials" not in plan


def test_repeated_trials_are_in_the_report(tmp_path):
    entry = {"block": 1, "scenario": "tests", "agent": "codex", "condition": "control"}
    plan = {
        "messages": {},
        "scenarios": {"tests": {"prefixes": []}},
        "conditions": {"control": {"hook": False, "deny": False}},
        "trials": [{"id": "t01", **entry, "repeats": None}],
        "repeated_trials": [{"id": "t02", **entry, "repeats": "t01"}],
    }
    (tmp_path / "plan.json").write_text(json.dumps(plan))
    assert [(row.trial, row.repeats) for row in collect_run(tmp_path)] == [("t01", ""), ("t02", "t01")]


def test_only_a_hook_condition_asks_harbor_for_the_log(variants, tmp_path):
    for (_, condition), variant in variants.items():
        hook = variant.condition.hook
        config = runner.trial_config(variant.task_dir, {}, "t01-x", tmp_path / "jobs/x", tmp_path, hook)
        wanted = [{"source": "/var/spool/hooklog", "destination": "hooklog"}] if hook else []
        assert config["artifacts"] == wanted, condition


def test_no_task_opens_the_network(study):
    """A trial that Harbor refuses must stay refused. There is no way back to an open network."""
    for scenario in study.scenarios.values():
        task = tomllib.loads((study.root / scenario.task / "task.toml").read_text())
        modes = [task[phase]["network_mode"] for phase in ("environment", "agent", "verifier")]
        assert modes == ["no-network", "allowlist", "no-network"]


def test_preflight_asks_harbor_if_the_network_can_be_limited(study_copy, monkeypatch):
    monkeypatch.setattr(runner.Path, "is_file", lambda self: True)
    monkeypatch.setattr(runner.subprocess, "run", lambda *args, **kwargs: subprocess.CompletedProcess([], 0))
    answer = {"works": False}
    probe = "harbor.environments.docker.docker.DockerEnvironment._egress_control_kernel_support"
    monkeypatch.setattr(probe, lambda: answer["works"])
    with pytest.raises(runner.SetupError, match="cannot limit the network"):
        runner.preflight(study_copy, "x")
    answer["works"] = True
    runner.preflight(study_copy, "x")


def test_preflight_names_what_is_missing(study_copy, monkeypatch):
    monkeypatch.setenv("HOME", str(study_copy.root))
    assert runner.read_api_key(study_copy) is None
    with pytest.raises(runner.SetupError, match="ANTHROPIC_API_KEY is missing"):
        runner.preflight(study_copy, None)
    with pytest.raises(runner.SetupError, match="codex login"):
        runner.preflight(study_copy, "x")
