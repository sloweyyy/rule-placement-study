"""Load study.toml."""

import tomllib
from dataclasses import dataclass, replace
from pathlib import Path


@dataclass(frozen=True)
class Rule:
    text: str
    block_message: str
    prefixes: list[list[str]]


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
class Study:
    root: Path
    task: str
    repeats: int
    concurrency: int
    seed: int
    default_conditions: list[str]
    rule: Rule
    agents: dict[str, Agent]
    conditions: dict[str, Condition]

    def block_message(self, condition: Condition) -> str | None:
        """Return what the hook of this condition tells the agent, or None without a hook."""
        if not condition.hook:
            return None
        return (condition.block_message or self.rule.block_message).replace("{rule}", self.rule.text)

    def with_conditions(self, names: list[str]) -> "Study":
        """Return the study with only these conditions. They keep the order of the study file."""
        unknown = [name for name in names if name not in self.conditions]
        if unknown:
            known = ", ".join(self.conditions)
            raise ValueError(f"unknown condition: {', '.join(map(repr, unknown))}. Known: {known}")
        return replace(self, conditions={n: c for n, c in self.conditions.items() if n in names})


def load_study(path: Path) -> Study:
    data = tomllib.loads(path.read_text())
    return Study(
        root=path.resolve().parent,
        task=data["task"],
        repeats=data["repeats"],
        concurrency=data["concurrency"],
        seed=data["seed"],
        default_conditions=data["default_conditions"],
        rule=Rule(**data["rule"]),
        agents={name: Agent(name=name, **fields) for name, fields in data["agents"].items()},
        conditions={name: Condition(name=name, **fields) for name, fields in data["conditions"].items()},
    )
