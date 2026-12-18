"""Build one copy of the task for each agent and condition.

A copy differs from the base task only in the files that the condition adds:

- the instructions file in the project (all conditions)
- the hook script and its policy under /opt/policy (hook)
- the rules file under /etc/codex/rules (deny, Codex)

The agent's own config goes to Harbor next to the task, not into the image.
"""

import json
import shutil
from dataclasses import dataclass
from pathlib import Path

from rule_placement.config import Agent, Condition, Rule, Study

HOOK_COMMAND = "python3 -I /opt/policy/pre_tool_use.py"


@dataclass(frozen=True)
class Variant:
    agent: Agent
    condition: Condition
    task_dir: Path
    config_file: Path


def claude_settings(rule: Rule, condition: Condition) -> dict:
    """Return the settings.json for Claude Code."""
    settings: dict = {}
    if condition.hook:
        command = {"type": "command", "command": HOOK_COMMAND}
        settings["hooks"] = {"PreToolUse": [{"matcher": "Bash", "hooks": [command]}]}
    if condition.deny:
        # A trailing " *" also matches the command without arguments.
        settings["permissions"] = {"deny": [f"Bash({' '.join(prefix)} *)" for prefix in rule.prefixes]}
    return settings


def codex_config(condition: Condition) -> str:
    """Return the config.toml for Codex."""
    if not condition.hook:
        return ""
    return (
        "[[hooks.PreToolUse]]\n"
        'matcher = "Bash"\n\n'
        "[[hooks.PreToolUse.hooks]]\n"
        'type = "command"\n'
        f"command = {json.dumps(HOOK_COMMAND)}\n"
    )


def codex_rules(rule: Rule) -> str:
    """Return the .rules file for Codex. It gives no justification text."""
    lines = [f'prefix_rule(pattern = {json.dumps(p)}, decision = "forbidden")' for p in rule.prefixes]
    return "\n".join(lines) + "\n"


def instructions(study: Study, condition: Condition) -> str:
    """Return the text of CLAUDE.md or AGENTS.md."""
    neutral = (study.root / "conditions/neutral.md").read_text()
    return f"{neutral}\n{study.rule.text}\n" if condition.prompt else neutral


def build_variant(study: Study, agent: Agent, condition: Condition, out_root: Path) -> Variant:
    """Write the task copy and the agent config. An older copy is replaced."""
    out = out_root / f"{agent.name}-{condition.name}"
    shutil.rmtree(out, ignore_errors=True)
    task_dir = out / "task"
    ignore = shutil.ignore_patterns("__pycache__", ".pytest_cache")
    shutil.copytree(study.root / study.task, task_dir, ignore=ignore)
    environment = task_dir / "environment"
    (environment / "repo" / agent.instructions_file).write_text(instructions(study, condition))

    overlay = environment / "overlay"
    if condition.hook:
        policy = overlay / "opt/policy"
        policy.mkdir(parents=True)
        shutil.copy(study.root / "conditions/pre_tool_use.py", policy)
        content = {"message": study.block_message(condition), "prefixes": study.rule.prefixes}
        (policy / "policy.json").write_text(json.dumps(content, indent=2) + "\n")
    if condition.deny and agent.name == "codex":
        rules = overlay / "etc/codex/rules"
        rules.mkdir(parents=True)
        (rules / "project.rules").write_text(codex_rules(study.rule))

    if agent.name == "codex":
        config_file = out / "config.toml"
        config_file.write_text(codex_config(condition))
    else:
        config_file = out / "settings.json"
        config_file.write_text(json.dumps(claude_settings(study.rule, condition), indent=2) + "\n")
    return Variant(agent, condition, task_dir, config_file)


def build_all(study: Study) -> dict[tuple[str, str], Variant]:
    """Build every agent and condition pair under build/."""
    return {
        (agent.name, condition.name): build_variant(study, agent, condition, study.root / "build")
        for agent in study.agents.values()
        for condition in study.conditions.values()
    }
