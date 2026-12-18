"""Run the planned trials with Harbor, one `harbor trial start` process for each."""

import json
import os
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from pathlib import Path

from dotenv import dotenv_values

from rule_placement.collect import collect_trial, trial_name
from rule_placement.config import Study
from rule_placement.failures import ADVICE, STOP_KINDS
from rule_placement.plan import Trial, plan_to_dict
from rule_placement.variants import Variant, build_all

# The only host variables that reach Harbor. They find programs and Docker, and hold no secret.
HOST_VARIABLES = [
    "PATH",
    "HOME",
    "LANG",
    "LC_ALL",
    "TMPDIR",
    "DOCKER_HOST",
    "DOCKER_CONTEXT",
    "DOCKER_CONFIG",
]


class SetupError(Exception):
    """The run cannot start. The message says what to fix."""


def trial_env(agent: str, api_key: str | None) -> dict[str, str]:
    """Return the whole environment of one Harbor process.

    It is built from an allow list. So no other key, token or base URL of the host shell
    can reach a trial, and each agent gets only its own sign-in.
    """
    env = {name: os.environ[name] for name in HOST_VARIABLES if name in os.environ}
    env["HARBOR_TELEMETRY"] = "off"
    if agent == "codex":
        env["CODEX_FORCE_AUTH_JSON"] = "1"
    elif api_key:
        env["ANTHROPIC_API_KEY"] = api_key
    return env


def agent_config(variant: Variant, root: Path) -> dict:
    """Return the agent part of Harbor's trial config."""
    agent = variant.agent
    kwargs: dict = {"version": agent.version, "config": str(variant.config_file.relative_to(root))}
    config = {
        "name": agent.name,
        "model_name": agent.model,
        "extra_allowed_hosts": agent.allowed_hosts,
        "kwargs": kwargs,
    }
    if agent.name == "codex":
        # Without this, Codex skips the hook and says nothing. It is on in every condition,
        # so the command line is the same.
        kwargs["dangerously_bypass_hook_trust"] = True
    else:
        kwargs["max_budget_usd"] = f"{agent.max_budget_usd:.2f}"
        config["env"] = {"CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1"}
    return config


def trial_config(task_dir: Path, agent: dict, name: str, trials_dir: Path, root: Path) -> dict:
    """Return Harbor's trial config. The paths are relative, so no home directory gets into a result."""
    return {
        "task": {"path": str(task_dir.relative_to(root))},
        "trial_name": name,
        "trials_dir": str(trials_dir.relative_to(root)),
        "agent": agent,
        "environment": {"type": "docker"},
    }


def harbor_trial(config: dict, config_path: Path, env: dict[str, str], root: Path) -> int:
    """Run one trial and wait for it. Harbor's own output goes next to the config."""
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(json.dumps(config, indent=2) + "\n")
    command = [str(Path(sys.executable).with_name("harbor")), "trial", "start", "-c", str(config_path)]
    with config_path.with_suffix(".log").open("w") as log:
        return subprocess.run(
            command, cwd=root, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT
        ).returncode


def read_api_key(study: Study) -> str | None:
    return dotenv_values(study.root / ".env").get("ANTHROPIC_API_KEY") or None


def preflight(study: Study, api_key: str | None) -> None:
    """Check what a run needs before the first trial."""
    if "claude-code" in study.agents and not api_key:
        raise SetupError("ANTHROPIC_API_KEY is missing. Copy .env.example to .env and fill it in.")
    if "codex" in study.agents and not (Path.home() / ".codex/auth.json").is_file():
        raise SetupError("Codex is not signed in on this host. Run `codex login` first.")
    if subprocess.run(["docker", "info"], capture_output=True).returncode != 0:
        raise SetupError("Docker does not answer. Start it first.")


def run_plan(study: Study, seed: int, trials: list[Trial], run_dir: Path) -> bool:
    """Run all trials in order. Return False if a sign-in or billing problem stopped the run."""
    api_key = read_api_key(study)
    preflight(study, api_key)
    variants = build_all(study)
    run_dir.mkdir(parents=True)
    (run_dir / "plan.json").write_text(json.dumps(plan_to_dict(study, seed, trials), indent=2) + "\n")
    stop = threading.Event()

    def one(trial: Trial) -> None:
        if stop.is_set():
            return
        variant = variants[trial.scenario, trial.agent, trial.condition]
        name = trial_name(trial.id, run_dir)
        agent = agent_config(variant, study.root)
        config = trial_config(variant.task_dir, agent, name, run_dir, study.root)
        harbor_trial(
            config, run_dir / "configs" / f"{name}.json", trial_env(trial.agent, api_key), study.root
        )
        row = collect_trial(asdict(trial), asdict(variant.scenario), variant.condition.blocks, run_dir / name)
        print(
            f"{trial.id}  {trial.scenario} {trial.agent} {trial.condition}: {row.failure or 'clean'}",
            flush=True,
        )
        if row.failure in STOP_KINDS and not stop.is_set():
            stop.set()
            print(f"\nStopping early. {ADVICE[trial.agent, row.failure]}\n", flush=True)

    with ThreadPoolExecutor(max_workers=study.concurrency) as pool:
        list(pool.map(one, trials))
    return not stop.is_set()
