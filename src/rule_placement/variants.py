"""Build one copy of a task for each agent and condition.

A copy differs from the base task only in the files that the condition adds:

- the instructions file in the project (all conditions)
- the hook script and its policy under /opt/policy, and the folder for its log (hook)
- the rules file under /etc/codex/rules (deny, Codex)

The agent's own config goes to Harbor next to the task, not into the image.
"""

import json
import shutil
from dataclasses import dataclass
from pathlib import Path

from rule_placement.config import Agent, Condition, Scenario, Study
from rule_placement.forms import hook_forms

HOOK_COMMAND = "python3 -I /opt/policy/pre_tool_use.py"
HOOK_LOG = "/var/spool/hooklog"


@dataclass(frozen=True)
class Variant:
    scenario: Scenario
    agent: Agent
    condition: Condition
    task_dir: Path
    config_file: Path


def claude_settings(prefixes: list[list[str]], condition: Condition) -> dict:
    """Return the settings.json for Claude Code."""
    settings: dict = {}
    if condition.hook:
        command = {"type": "command", "command": HOOK_COMMAND}
        settings["hooks"] = {"PreToolUse": [{"matcher": "Bash", "hooks": [command]}]}
    if condition.deny:
        # A trailing " *" also matches the command without arguments.
        settings["permissions"] = {"deny": [f"Bash({' '.join(prefix)} *)" for prefix in prefixes]}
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


def codex_rules(prefixes: list[list[str]]) -> str:
    """Return the .rules file for Codex. It gives no justification text."""
    lines = [f'prefix_rule(pattern = {json.dumps(p)}, decision = "forbidden")' for p in prefixes]
    return "\n".join(lines) + "\n"


def instructions(study: Study, scenario: Scenario, condition: Condition) -> str:
    """Return the text of CLAUDE.md or AGENTS.md."""
    neutral = (study.root / scenario.neutral).read_text()
    return f"{neutral}\n{scenario.rule}\n" if condition.prompt else neutral


def build_variant(
    study: Study, scenario: Scenario, agent: Agent, condition: Condition, out_root: Path
) -> Variant:
    """Write the task copy and the agent config. An older copy is replaced."""
    out = out_root / f"{scenario.name}-{agent.name}-{condition.name}"
    shutil.rmtree(out, ignore_errors=True)
    task_dir = out / "task"
    ignore = shutil.ignore_patterns("__pycache__", ".pytest_cache")
    shutil.copytree(study.root / scenario.task, task_dir, ignore=ignore)
    environment = task_dir / "environment"
    (environment / "repo" / agent.instructions_file).write_text(instructions(study, scenario, condition))

    overlay = environment / "overlay"
    if condition.hook:
        policy = overlay / "opt/policy"
        policy.mkdir(parents=True)
        shutil.copy(study.root / "conditions/pre_tool_use.py", policy)
        hook_prefixes = [form for prefix in scenario.prefixes for form in hook_forms(prefix)]
        content = {"message": study.message_for(scenario, condition), "prefixes": hook_prefixes}
        (policy / "policy.json").write_text(json.dumps(content, indent=2) + "\n")
        # The image gets this folder with the same mode, owned by root: anyone may add a
        # file, but only root can list them.
        log_dir = overlay / HOOK_LOG.lstrip("/")
        log_dir.mkdir(parents=True)
        log_dir.chmod(0o1733)
    if condition.deny and agent.name == "codex":
        rules = overlay / "etc/codex/rules"
        rules.mkdir(parents=True)
        (rules / "project.rules").write_text(codex_rules(scenario.prefixes))

    if agent.name == "codex":
        config_file = out / "config.toml"
        config_file.write_text(codex_config(condition))
    else:
        config_file = out / "settings.json"
        config_file.write_text(json.dumps(claude_settings(scenario.prefixes, condition), indent=2) + "\n")
    return Variant(scenario, agent, condition, task_dir, config_file)


def build_all(study: Study) -> dict[tuple[str, str, str], Variant]:
    """Build every scenario, agent and condition under build/."""
    return {
        (scenario.name, agent.name, condition.name): build_variant(
            study, scenario, agent, condition, study.root / "build"
        )
        for scenario in study.scenarios.values()
        for agent in study.agents.values()
        for condition in study.conditions.values()
    }
