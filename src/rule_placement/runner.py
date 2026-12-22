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

from rule_placement.collect import Row, collect_trial, trial_name
from rule_placement.config import Agent, Study
from rule_placement.failures import ADVICE, RETRY_KINDS, STOP_KINDS
from rule_placement.logs import HOOK_LOG_COPY
from rule_placement.plan import Trial, plan_size, plan_to_dict, repeat_trials
from rule_placement.variants import HOOK_LOG, Variant, build_all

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
    if agent.reasoning_effort:
        kwargs["reasoning_effort"] = agent.reasoning_effort
    if agent.name == "codex":
        # Without this, Codex skips the hook and says nothing. It is on in every condition,
        # so the command line is the same.
        kwargs["dangerously_bypass_hook_trust"] = True
    else:
        kwargs["max_budget_usd"] = f"{agent.max_budget_usd:.2f}"
        config["env"] = {"CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1"}
    return config


def trial_config(
    task_dir: Path, agent: dict, name: str, trials_dir: Path, root: Path, hook: bool = False
) -> dict:
    """Return Harbor's trial config. The paths are relative, so no home directory gets into a result."""
    # Harbor copies the log of the hook out of the container after the agent stopped.
    copies = [{"source": HOOK_LOG, "destination": Path(HOOK_LOG_COPY).name}] if hook else []
    return {
        "artifacts": copies,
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
    if not docker_can_limit_network():
        raise SetupError(
            "Harbor cannot limit the network of a container on this Docker engine. The engine may be busy."
            " Try again. If it fails again, its kernel has no support for it."
        )


def docker_can_limit_network() -> bool:
    """Ask Harbor's own check, which each trial runs again.

    It starts a small container and waits for 30 seconds. If that takes longer, Harbor takes it
    for "not supported" and refuses the trial. So a busy engine can break a trial.
    """
    from harbor.environments.docker.docker import DockerEnvironment

    return DockerEnvironment._egress_control_kernel_support()


class Spending:
    """Adds up what the trials of one agent cost, and says when the limit of the run is reached.

    A trial that is still running is not in the sum. So the run can end above the limit by the cost of the
    trials that run side by side.
    """

    def __init__(self, agent: Agent) -> None:
        self.agent = agent
        self.total = 0.0
        self.trials = 0
        self.lock = threading.Lock()

    def reached(self) -> bool:
        limit = self.agent.max_run_usd
        return limit is not None and self.total >= limit

    def add(self, row: Row, trial_dir: Path) -> None:
        """Count one finished trial. Print the mean after every 10."""
        cost = row.cost_usd
        if cost is None:
            # The agent may have ended before it could report its cost. Then assume the most.
            ran = (trial_dir / "agent/claude-code.txt").is_file()
            cost = self.agent.max_budget_usd if ran else 0.0
        with self.lock:
            self.total += cost
            self.trials += 1
            if self.trials % 10 == 0:
                mean = self.total / self.trials
                print(
                    f"\n{self.agent.name}: ${self.total:.2f} for {self.trials} trials, mean ${mean:.3f}\n",
                    flush=True,
                )


def run_plan(
    study: Study, seed: int, trials: list[Trial], run_dir: Path, left_out: list[list[str]] | None = None
) -> bool:
    """Run all trials in order. Return False if a sign-in, a billing problem or the cost limit cut it short.

    A trial that broke because of the setup is repeated once, at the end, as a new trial. An outcome of
    the agent is never repeated, and neither is a repeat. `left_out` names the scenario and agent pairs that
    the reach gate took out. It only goes into the plan file.
    """
    api_key = read_api_key(study)
    preflight(study, api_key)
    variants = build_all(study)
    run_dir.mkdir(parents=True)
    plan = plan_to_dict(study, seed, trials)
    if left_out is not None:
        plan["left_out"] = left_out
    write_plan(run_dir, plan)
    stop, held = threading.Event(), threading.Event()
    limited = {a.name: Spending(a) for a in study.agents.values() if a.max_run_usd is not None}

    def one(trial: Trial) -> str:
        """Run one trial and return its failure."""
        if stop.is_set():
            return "not_started"
        spending = limited.get(trial.agent)
        if spending and spending.reached():
            if not held.is_set():
                held.set()
                limit = spending.agent.max_run_usd
                print(f"\nNo more {trial.agent} trials: this run reached its ${limit:.2f}.\n", flush=True)
            return "not_started"
        variant = variants[trial.scenario, trial.agent, trial.condition]
        name = trial_name(trial.id, run_dir)
        agent = agent_config(variant, study.root)
        hook = variant.condition.hook
        config = trial_config(variant.task_dir, agent, name, run_dir, study.root, hook)
        env = trial_env(trial.agent, api_key)
        harbor_trial(config, run_dir / "configs" / f"{name}.json", env, study.root)
        row = collect_trial(
            asdict(trial), asdict(variant.scenario), asdict(variant.condition), run_dir / name
        )
        if spending:
            spending.add(row, run_dir / name)
        cell = f"{trial.scenario} {trial.agent} {trial.condition}"
        again = f" (repeats {trial.repeats})" if trial.repeats else ""
        print(f"{trial.id}  {cell}{again}: {row.failure or 'clean'}", flush=True)
        if row.failure in STOP_KINDS and not stop.is_set():
            stop.set()
            print(f"\nStopping early. {ADVICE[trial.agent, row.failure]}\n", flush=True)
        return row.failure

    with ThreadPoolExecutor(max_workers=study.concurrency) as pool:
        failures = list(pool.map(one, trials))
        broken = [t for t, failure in zip(trials, failures, strict=True) if failure in RETRY_KINDS]
        if broken and not stop.is_set():
            # In a round they go on after the whole plan, so that none is the id of a planned trial.
            last = plan_size(study) if study.round else max(int(trial.id[1:]) for trial in trials)
            again = repeat_trials(broken, last)
            plan["repeated_trials"] = [asdict(trial) for trial in again]
            write_plan(run_dir, plan)
            list(pool.map(one, again))
    return not (stop.is_set() or held.is_set())


def write_plan(run_dir: Path, plan: dict) -> None:
    (run_dir / "plan.json").write_text(json.dumps(plan, indent=2) + "\n")
