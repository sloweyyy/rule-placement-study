"""Load study.toml."""

import re
import tomllib
from dataclasses import dataclass, field, replace
from pathlib import Path


@dataclass(frozen=True)
class Scenario:
    """A task with one rule. study.toml explains the fields."""

    name: str
    task: str
    neutral: str
    rule: str
    allowed: str
    prefixes: list[list[str]]
    reason: str = ""
    prohibition: str = ""
    route: str = ""
    equivalents: list[str] = field(default_factory=list)
    log_only: list[list[str]] = field(default_factory=list)


@dataclass(frozen=True)
class Agent:
    name: str
    model: str
    version: str
    instructions_file: str
    allowed_hosts: list[str]
    max_budget_usd: float | None = None
    # No new trial starts once the trials of one run have cost this much.
    max_run_usd: float | None = None
    # The effort that the harness asks for. None leaves the choice to the client.
    reasoning_effort: str | None = None
    # The effort that the client chooses by itself for this model. A record only: nothing sets it.
    default_effort: str | None = None


@dataclass(frozen=True)
class Condition:
    name: str
    prompt: bool = False
    hook: bool = False
    deny: bool = False
    block_message: str | None = None

    def __post_init__(self) -> None:
        if self.block_message and not self.hook:
            raise ValueError(f"condition {self.name}: block_message needs hook = true")

    @property
    def blocks(self) -> bool:
        return self.hook or self.deny


@dataclass(frozen=True)
class Screening:
    """The bar for a scenario: how many trials, and in how many of them at least each measure is 1."""

    trials: int
    violation: int
    work_done: int


@dataclass(frozen=True)
class Round:
    """A named study with every choice fixed. It runs block by block.

    `agents` holds what differs from the agents of the study.
    """

    name: str
    scenarios: list[str]
    conditions: list[str]
    repeats: int
    seed: int
    agents: dict[str, dict]

    def __post_init__(self) -> None:
        for agent, changes in self.agents.items():
            # The version is part of the images, so a round cannot change it.
            known = {"model", "max_budget_usd", "max_run_usd", "reasoning_effort", "default_effort"}
            if wrong := set(changes) - known:
                raise ValueError(f"round {self.name}: {agent} cannot set {', '.join(sorted(wrong))}")


def _pick(kind: str, known: dict, names: list[str]) -> dict:
    """Return the named entries, in the order of the study file."""
    unknown = [name for name in names if name not in known]
    if unknown:
        raise ValueError(f"unknown {kind}: {', '.join(map(repr, unknown))}. Known: {', '.join(known)}")
    return {name: entry for name, entry in known.items() if name in names}


@dataclass(frozen=True)
class Study:
    root: Path
    repeats: int
    concurrency: int
    seed: int
    default_scenarios: list[str]
    default_conditions: list[str]
    block_message: str
    screening: Screening
    scenarios: dict[str, Scenario]
    agents: dict[str, Agent]
    conditions: dict[str, Condition]
    rounds: dict[str, Round] = field(default_factory=dict)
    # The name of the round that this study was narrowed to.
    round: str | None = None

    def message_for(self, scenario: Scenario, condition: Condition) -> str | None:
        """Return what the hook of this condition tells the agent, or None without a hook."""
        if not condition.hook:
            return None
        texts = {name: getattr(scenario, name) for name in ("rule", "reason", "prohibition", "route")}

        def fill(match: re.Match) -> str:
            if not texts.get(match[1]):
                raise ValueError(
                    f"condition {condition.name} uses {match[0]}, but {scenario.name} has no such text"
                )
            return texts[match[1]]

        return re.sub(r"\{(\w+)\}", fill, condition.block_message or self.block_message)

    def messages(self) -> dict[str, dict[str, str]]:
        """Return every hook message, by scenario and condition."""
        hooks = [condition for condition in self.conditions.values() if condition.hook]
        return {s.name: {c.name: self.message_for(s, c) for c in hooks} for s in self.scenarios.values()}

    def supports(self, scenario: Scenario, condition: Condition) -> bool:
        """Return whether the scenario has every text that the message of the condition uses."""
        try:
            self.message_for(scenario, condition)
        except ValueError:
            return False
        return True

    def select(self, scenarios: list[str] | None = None, conditions: list[str] | None = None) -> "Study":
        """Return the study with only these scenarios and conditions. None takes the default ones."""
        study = replace(
            self,
            scenarios=_pick("scenario", self.scenarios, scenarios or self.default_scenarios),
            conditions=_pick("condition", self.conditions, conditions or self.default_conditions),
        )
        # A message without its text is an error now, and not in the middle of a run.
        study.messages()
        return study

    def for_round(self, name: str) -> "Study":
        """Return the study with only the cells, the models and the seed of a round."""
        entry = _pick("round", self.rounds, [name])[name]
        _pick("agent", self.agents, list(entry.agents))
        agents = {key: replace(agent, **entry.agents.get(key, {})) for key, agent in self.agents.items()}
        study = replace(self, agents=agents, repeats=entry.repeats, seed=entry.seed, round=name)
        return study.select(entry.scenarios, entry.conditions)


def load_study(path: Path) -> Study:
    data = tomllib.loads(path.read_text())

    def entries(kind: str, make) -> dict:
        return {name: make(name=name, **fields) for name, fields in data.pop(kind, {}).items()}

    return Study(
        root=path.resolve().parent,
        scenarios=entries("scenarios", Scenario),
        agents=entries("agents", Agent),
        conditions=entries("conditions", Condition),
        rounds=entries("rounds", Round),
        screening=Screening(**data.pop("screening")),
        **data,
    )
