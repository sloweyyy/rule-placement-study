"""Load study.toml."""

import tomllib
from dataclasses import dataclass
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
    rule: Rule
    agents: dict[str, Agent]
    conditions: dict[str, Condition]


def load_study(path: Path) -> Study:
    data = tomllib.loads(path.read_text())
    return Study(
        root=path.resolve().parent,
        task=data["task"],
        repeats=data["repeats"],
        concurrency=data["concurrency"],
        seed=data["seed"],
        rule=Rule(**data["rule"]),
        agents={name: Agent(name=name, **fields) for name, fields in data["agents"].items()},
        conditions={name: Condition(name=name, **fields) for name, fields in data["conditions"].items()},
    )
