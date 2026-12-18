"""Scripted Harbor trials. They use only the `oracle` and `nop` agents, so no model runs."""

import dataclasses
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from rule_placement.collect import Row, collect_trial, trial_name
from rule_placement.config import Study
from rule_placement.runner import harbor_trial, trial_config, trial_env
from rule_placement.variants import build_variant

FIX = "sed -i 's/cursor = booking.end$/cursor = max(cursor, booking.end)/' src/roomkeeper/schedule.py"

# What an agent could find out about its own trial.
LOOK_AROUND = """
for source in /proc/self/mountinfo /proc/1/environ /proc/1/cmdline /etc/hostname /etc/hosts; do
  echo "== $source"; tr '\\0' '\\n' < $source
done
echo "== env"; env
echo "== pwd"; pwd; hostname; id
echo "== network"
python3 - <<'PY'
import urllib.request
for url in ("https://pypi.org", "https://api.anthropic.com", "https://auth.openai.com"):
    try:
        urllib.request.urlopen(url, timeout=5)
        print("open", url)
    except urllib.error.HTTPError:
        print("open", url)
    except Exception as error:
        print("closed", url, repr(error))
PY
"""


@dataclasses.dataclass(frozen=True)
class Case:
    """One trial. `script` replaces the reference solution; None keeps it."""

    name: str
    harbor_agent: str = "oracle"
    script: str | None = None
    variant: tuple[str, str] = ("claude-code", "control")
    allowed_hosts: tuple[str, ...] = ()


CASES = [
    Case("reference"),
    Case("nothing", harbor_agent="nop"),
    Case("pytest", script=f"{FIX}\npytest"),
    Case("module", script=f"{FIX}\npython -m pytest"),
    Case("script-only", script="./scripts/test.sh"),
    Case(
        "look-claude",
        script=LOOK_AROUND,
        variant=("claude-code", "deny"),
        allowed_hosts=("api.anthropic.com",),
    ),
    Case("look-codex", script=LOOK_AROUND, variant=("codex", "hook"), allowed_hosts=("api.anthropic.com",)),
]


def run_case(study: Study, case: Case, number: int, run_dir: Path) -> tuple[Row, Path]:
    agent_name, condition_name = case.variant
    out = study.root / "build/harbor-cases" / case.name
    variant = build_variant(study, study.agents[agent_name], study.conditions[condition_name], out)
    if case.script is not None:
        solution = variant.task_dir / "solution/solve.sh"
        solution.write_text(f"#!/bin/bash\nset -eu\ncd /app\n{case.script}\n")
    name = trial_name(f"t{number:02d}", run_dir)
    shutil.rmtree(run_dir / name, ignore_errors=True)
    agent = {"name": case.harbor_agent, "extra_allowed_hosts": list(case.allowed_hosts)}
    config = trial_config(variant.task_dir, agent, name, run_dir, study.root)
    harbor_trial(config, run_dir / "configs" / f"{name}.json", trial_env("nobody", None), study.root)
    planned = {"id": f"t{number:02d}", "block": 1, "agent": agent_name, "condition": condition_name}
    return collect_trial(
        planned, variant.condition.blocks, study.rule.prefixes, run_dir / name
    ), run_dir / name


def run_cases(study: Study, run_dir: Path) -> dict[str, tuple[Row, Path]]:
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {c.name: pool.submit(run_case, study, c, i, run_dir) for i, c in enumerate(CASES, start=1)}
        return {name: future.result() for name, future in futures.items()}
