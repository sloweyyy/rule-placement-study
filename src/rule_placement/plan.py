"""Build the run plan: which trial runs when."""

import random
from dataclasses import asdict, dataclass

from rule_placement.config import Study


@dataclass(frozen=True)
class Trial:
    """One planned trial. The id says nothing about the condition, because the agent could see it."""

    id: str
    block: int
    agent: str
    condition: str


def build_plan(study: Study, seed: int) -> list[Trial]:
    """Return the trials in run order.

    Each block holds every agent and condition pair once, in random order. So a drift over
    time touches all conditions alike. The same seed gives the same order.
    """
    rng = random.Random(seed)
    cells = [(agent, condition) for agent in study.agents for condition in study.conditions]
    trials = []
    for block in range(1, study.repeats + 1):
        for agent, condition in rng.sample(cells, len(cells)):
            trials.append(Trial(f"t{len(trials) + 1:02d}", block, agent, condition))
    return trials


def plan_to_dict(study: Study, seed: int, trials: list[Trial]) -> dict:
    agents = {a.name: {"model": a.model, "version": a.version} for a in study.agents.values()}
    return {
        "seed": seed,
        "repeats": study.repeats,
        "task": study.task,
        "rule": asdict(study.rule),
        "agents": agents,
        "conditions": {
            c.name: {**asdict(c), "block_message": study.block_message(c)} for c in study.conditions.values()
        },
        "trials": [asdict(trial) for trial in trials],
    }


def format_plan(study: Study, seed: int, trials: list[Trial]) -> str:
    """Return the plan as text, one line for each block."""
    lines = [
        f"{len(trials)} trials = {len(study.agents)} agents"
        f" x {len(study.conditions)} {'condition' if len(study.conditions) == 1 else 'conditions'}"
        f" x {study.repeats} {'repeat' if study.repeats == 1 else 'repeats'}",
        f"conditions: {', '.join(study.conditions)}",
        f"seed {seed}, concurrency {study.concurrency}",
        "",
    ]
    for agent in study.agents.values():
        count = sum(trial.agent == agent.name for trial in trials)
        if agent.max_budget_usd is None:
            cap = "no spend cap (ChatGPT sign-in)"
        else:
            cap = f"at most ${agent.max_budget_usd:.2f} per trial, ${agent.max_budget_usd * count:.2f} in all"
        lines.append(f"{agent.name} {agent.version}, {agent.model}: {count} trials, {cap}")
    lines.append("")
    lines += [f"{t.id}  block {t.block}  {t.agent:<12} {t.condition}" for t in trials]
    return "\n".join(lines)
