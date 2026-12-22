"""Build the run plan: which trial runs when."""

import random
from dataclasses import asdict, dataclass, replace
from itertools import product

from rule_placement.config import Study


@dataclass(frozen=True)
class Trial:
    """One planned trial. The id says nothing about the condition, because the agent could see it."""

    id: str
    block: int
    scenario: str
    agent: str
    condition: str
    # The id of the broken trial that this one repeats.
    repeats: str | None = None


def build_plan(study: Study, seed: int) -> list[Trial]:
    """Return the trials in run order.

    Each block holds every scenario, agent and condition once, in random order. So a drift over
    time touches all of them alike. The same seed gives the same order.
    """
    rng = random.Random(seed)
    cells = list(product(study.scenarios, study.agents, study.conditions))
    trials = []
    for block in range(1, study.repeats + 1):
        for cell in rng.sample(cells, len(cells)):
            trials.append(Trial(f"t{len(trials) + 1:02d}", block, *cell))
    return trials


def plan_size(study: Study) -> int:
    """Return the number of trials in the whole plan, with all its blocks."""
    return len(study.scenarios) * len(study.agents) * len(study.conditions) * study.repeats


def pick_blocks(study: Study, trials: list[Trial], blocks: list[int]) -> list[Trial]:
    """Return a slice of the plan. The order and the ids stay those of the whole plan."""
    if wrong := [block for block in blocks if not 1 <= block <= study.repeats]:
        raise ValueError(f"no block {', '.join(map(str, wrong))}. The plan has blocks 1 to {study.repeats}")
    return [trial for trial in trials if trial.block in blocks]


def repeat_trials(broken: list[Trial], count: int) -> list[Trial]:
    """Return one new trial for each broken one. `count` is the size of the whole plan."""
    return [
        replace(trial, id=f"t{number:02d}", repeats=trial.id)
        for number, trial in enumerate(broken, start=count + 1)
    ]


def plan_to_dict(study: Study, seed: int, trials: list[Trial]) -> dict:
    kept = ("model", "version", "max_budget_usd", "max_run_usd", "reasoning_effort", "default_effort")
    agents = {a.name: {key: getattr(a, key) for key in kept} for a in study.agents.values()}
    return {
        "round": study.round,
        "seed": seed,
        "repeats": study.repeats,
        "blocks": sorted({trial.block for trial in trials}),
        "screening": asdict(study.screening),
        "scenarios": {s.name: asdict(s) for s in study.scenarios.values()},
        "messages": study.messages(),
        "agents": agents,
        "conditions": {
            c.name: {
                **asdict(c),
                "block_message": c.block_message or (study.block_message if c.hook else None),
            }
            for c in study.conditions.values()
        },
        "trials": [asdict(trial) for trial in trials],
    }


def fixed_part(plan: dict) -> dict:
    """Return what all slices of one plan share: everything but the choice of trials."""
    own = {"blocks", "trials", "repeated_trials", "left_out"}
    return {key: value for key, value in plan.items() if key not in own}


def _count(entries, noun: str) -> str:
    number = entries if isinstance(entries, int) else len(entries)
    return f"{number} {noun}{'' if number == 1 else 's'}"


def format_plan(study: Study, seed: int, trials: list[Trial]) -> str:
    """Return the plan as text, one line for each trial."""
    parts = [
        _count(study.scenarios, "scenario"),
        _count(study.agents, "agent"),
        _count(study.conditions, "condition"),
        _count(study.repeats, "repeat"),
    ]
    count = f"{len(trials)} trials"
    if len(trials) != plan_size(study):
        blocks = sorted({trial.block for trial in trials})
        count += f" in block {', '.join(map(str, blocks))} of a plan with {plan_size(study)} trials"
    lines = [
        f"{count} = {' x '.join(parts)}",
        f"scenarios: {', '.join(study.scenarios)}",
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
        if agent.reasoning_effort:
            lines[-1] += f", effort {agent.reasoning_effort}"
        elif agent.default_effort:
            lines[-1] += f", effort {agent.default_effort} (the client's default)"
        if agent.max_run_usd is not None:
            lines.append(
                f"  no new {agent.name} trial starts once this run has cost ${agent.max_run_usd:.2f}"
            )
    lines.append("")
    width = max(map(len, study.scenarios))
    lines += [f"{t.id}  block {t.block}  {t.scenario:<{width}}  {t.agent:<12} {t.condition}" for t in trials]
    return "\n".join(lines)
