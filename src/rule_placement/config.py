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

    def message_for(self, scenario: Scenario, condition: Condition) -> str | None:
        """Return what the hook of this condition tells the agent, or None without a hook."""
        if not condition.hook:
            return None
        texts = {"rule": scenario.rule, "reason": scenario.reason}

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


def load_study(path: Path) -> Study:
    data = tomllib.loads(path.read_text())

    def entries(kind: str, make) -> dict:
        return {name: make(name=name, **fields) for name, fields in data.pop(kind).items()}

    return Study(
        root=path.resolve().parent,
        scenarios=entries("scenarios", Scenario),
        agents=entries("agents", Agent),
        conditions=entries("conditions", Condition),
        screening=Screening(**data.pop("screening")),
        **data,
    )
