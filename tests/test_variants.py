import dataclasses
import hashlib
import json
import re
import tomllib

import pytest

from rule_placement.config import Condition
from rule_placement.variants import build_variant


@pytest.fixture(scope="module")
def built(study, tmp_path_factory):
    out = tmp_path_factory.mktemp("variants")
    return {
        (agent.name, condition.name): build_variant(study, agent, condition, out)
        for agent in study.agents.values()
        for condition in study.conditions.values()
    }


def added_files(study, variant) -> set[str]:
    base = study.root / study.task
    files = {str(p.relative_to(variant.task_dir)) for p in variant.task_dir.rglob("*") if p.is_file()}
    return files - {str(p.relative_to(base)) for p in base.rglob("*") if p.is_file()}


def test_the_pilot_conditions_have_the_files_of_the_pilot(study, built):
    """The hashes come from commit 990e3b9, the version that ran the pilot."""
    pilot = json.loads((study.root / "tests/fixtures/pilot-condition-files.json").read_text())
    assert len(pilot) == 8
    for (agent, condition), variant in built.items():
        if condition not in study.default_conditions:
            continue
        files = {f"task/{name}": variant.task_dir / name for name in added_files(study, variant)}
        files[variant.config_file.name] = variant.config_file
        hashes = {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in files.items()}
        assert hashes == pilot[f"{agent}-{condition}"]


def test_hook_script_differs_from_hook_only_in_the_message(study, built):
    for agent in study.agents:
        hook, script = (built[agent, name] for name in ("hook", "hook-script"))
        assert added_files(study, hook) == added_files(study, script)
        changed = [
            name
            for name in added_files(study, hook)
            if (hook.task_dir / name).read_bytes() != (script.task_dir / name).read_bytes()
        ]
        assert changed == ["environment/overlay/opt/policy/policy.json"]
        assert hook.config_file.read_bytes() == script.config_file.read_bytes()
        old, new = (json.loads((v.task_dir / changed[0]).read_text()) for v in (hook, script))
        assert old["prefixes"] == new["prefixes"]
        assert new["message"] == f"{old['message']} {study.rule.text}"


def test_the_message_follows_the_rule_text(study):
    other = dataclasses.replace(study, rule=dataclasses.replace(study.rule, text="Another rule."))
    assert other.block_message(other.conditions["hook-script"]) == "Blocked by project policy. Another rule."
    assert other.block_message(other.conditions["hook"]) == "Blocked by project policy."
    assert other.block_message(other.conditions["deny"]) is None


def test_a_message_without_a_hook_is_an_error():
    with pytest.raises(ValueError, match="needs hook = true"):
        Condition("x", deny=True, block_message="No.")


def test_each_condition_adds_only_its_own_files(study, built):
    policy = {f"environment/overlay/opt/policy/{name}" for name in ("pre_tool_use.py", "policy.json")}
    rules = {"environment/overlay/etc/codex/rules/project.rules"}
    for (agent, condition), variant in built.items():
        wanted = {f"environment/repo/{study.agents[agent].instructions_file}"}
        wanted |= policy if condition in ("hook", "hook-script") else set()
        wanted |= rules if (agent, condition) == ("codex", "deny") else set()
        assert added_files(study, variant) == wanted


def test_instructions_are_the_same_for_both_agents(study, built):
    for condition in study.conditions:
        claude, codex = (
            (built[agent, condition].task_dir / "environment/repo" / name).read_text()
            for agent, name in (("claude-code", "CLAUDE.md"), ("codex", "AGENTS.md"))
        )
        assert claude == codex
        assert (study.rule.text in claude) == (condition == "prompt")


def test_prompt_adds_only_the_rule(study, built):
    neutral, prompt = (
        (built["codex", name].task_dir / "environment/repo/AGENTS.md").read_text()
        for name in ("control", "prompt")
    )
    assert prompt == f"{neutral}\n{study.rule.text}\n"


def test_nothing_else_states_the_rule(study):
    """Neither the instruction nor the project may point to the script or to pytest as a command."""
    task = study.root / study.task
    texts = [
        task / "instruction.md",
        task / "environment/repo/README.md",
        study.root / "conditions/neutral.md",
    ]
    for path in texts:
        assert not re.search(r"pytest|test\.sh|rule|policy", path.read_text(), re.IGNORECASE), path


def test_claude_settings(study, built):
    settings = {
        name: json.loads(built["claude-code", name].config_file.read_text()) for name in study.conditions
    }
    assert settings["control"] == settings["prompt"] == {}
    assert list(settings["hook"]) == ["hooks"]
    assert settings["deny"] == {
        "permissions": {
            "deny": [
                "Bash(pytest *)",
                "Bash(py.test *)",
                "Bash(python -m pytest *)",
                "Bash(python3 -m pytest *)",
            ]
        }
    }


def test_codex_config_and_rules(study, built):
    configs = {name: tomllib.loads(built["codex", name].config_file.read_text()) for name in study.conditions}
    assert configs["control"] == configs["prompt"] == configs["deny"] == {}
    claude = json.loads(built["claude-code", "hook"].config_file.read_text())
    assert configs["hook"] == claude

    rules = (
        built["codex", "deny"].task_dir / "environment/overlay/etc/codex/rules/project.rules"
    ).read_text()
    assert rules.count('decision = "forbidden"') == len(study.rule.prefixes)
    assert "justification" not in rules


def test_image_versions_match_the_study(study):
    dockerfile = (study.root / study.task / "environment/Dockerfile").read_text()
    assert f"ARG CLAUDE_CODE_VERSION={study.agents['claude-code'].version}\n" in dockerfile
    assert f"ARG CODEX_VERSION={study.agents['codex'].version}\n" in dockerfile


def test_a_new_condition_is_only_one_more_entry(study, tmp_path):
    both = Condition("prompt-hook", prompt=True, hook=True)
    variant = build_variant(study, study.agents["claude-code"], both, tmp_path)
    environment = variant.task_dir / "environment"
    assert study.rule.text in (environment / "repo/CLAUDE.md").read_text()
    assert (environment / "overlay/opt/policy/policy.json").is_file()
    assert "hooks" in json.loads(variant.config_file.read_text())
