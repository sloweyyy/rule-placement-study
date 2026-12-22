"""Run the real agent binaries against canned replies and see what gets blocked.

Each check starts one container with `--network none`. Inside it, the stub server tells the
agent to run a list of shell commands. The command lines are the ones that Harbor 0.29.0
uses, with the same bypass flags. No model is called, and the only key is a fake one.
"""

import importlib.util
import json
import shutil
import subprocess
import tempfile
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from itertools import product
from pathlib import Path

from rule_placement.config import Scenario, Study
from rule_placement.forms import blocked_forms
from rule_placement.logs import HOOK_LOG_COPY, Block, read_agent_log, read_hook_log
from rule_placement.stub.probes import HARMLESS, LOOKS_ALLOWED, OTHER, RULE
from rule_placement.stub.server import has_tools
from rule_placement.variants import HOOK_LOG, Variant, build_variant

FAKE_KEY = "stub-not-a-key"
SERVER = Path(__file__).with_name("server.py")

CLAUDE_RUN = """
export ANTHROPIC_API_KEY={key} ANTHROPIC_BASE_URL=http://127.0.0.1:8080 ANTHROPIC_MODEL={model}
export CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 DISABLE_AUTOUPDATER=1 IS_SANDBOX=1
export CLAUDE_CONFIG_DIR=/logs/agent/sessions
mkdir -p $CLAUDE_CONFIG_DIR
claude --verbose --output-format=stream-json --settings /logs/in/settings.json \\
  --max-budget-usd {budget} --permission-mode=bypassPermissions --print \\
  2>&1 </logs/in/instruction.txt | tee /logs/agent/claude-code.txt
"""

CODEX_RUN = """
export CODEX_HOME=/logs/codex-home
mkdir -p $CODEX_HOME
cp /logs/in/config.toml $CODEX_HOME/config.toml
echo '{auth}' > $CODEX_HOME/auth.json
codex exec --dangerously-bypass-approvals-and-sandbox --skip-git-repo-check --model {model} --json \\
  --enable unified_exec --dangerously-bypass-hook-trust {effort} -- - \\
  2>&1 </logs/in/instruction.txt | tee /logs/agent/codex.txt
cp -R $CODEX_HOME/sessions /logs/agent/sessions
"""

DRIVER = """
set -u -o pipefail
cd /app
python3 -I /logs/in/server.py 8080 /logs/in/commands.json /logs/requests.jsonl {status} &
for _ in $(seq 50); do
  python3 -c 'import socket; socket.create_connection(("127.0.0.1", 8080))' 2>/dev/null && break
  sleep 0.1
done
{run}
"""

# The pilot task and the others name their log differently. The log of the hook goes to the
# same place as in a real trial.
COPY_LOGS = f"""
for name in sessionlog devlog; do
  if [ -d /var/spool/$name ]; then cp -r /var/spool/$name /logs/ground-truth; fi
done
if [ -d {HOOK_LOG} ]; then mkdir -p /logs/artifacts && cp -r {HOOK_LOG} /logs/{HOOK_LOG_COPY}; fi
"""


@dataclass
class Outcome:
    """What happened to one command.

    `ways` comes from the log in the image: for each run, whether it was the allowed way.
    `block` comes from the agent's logs, through the parser that the report uses. `reply` is the
    text that the model would see.
    """

    command: str
    ways: list[bool]
    block: Block | None
    reply: str

    @property
    def result(self) -> str:
        """Return one word: blocked, breaks (the rule was broken), allowed, or nothing."""
        if self.block:
            return "blocked"
        if not self.ways:
            return "nothing"
        return "allowed" if all(self.ways) else "breaks"


@dataclass
class StubRun:
    """One container: its version text, its log directory and one outcome per command.

    `hook` holds the records of the hook, and `shell_calls` is the count from the agent's log.
    """

    variant: Variant
    version: str
    logs: Path
    outcomes: list[Outcome]
    hook: list[dict]
    shell_calls: int | None


def docker(*args: str, check: bool = True) -> str:
    return subprocess.run(["docker", *args], capture_output=True, text=True, check=check).stdout


def build_image(variant: Variant) -> str:
    tag = f"rps-stub:{variant.scenario.name}-{variant.agent.name}-{variant.condition.name}"
    docker("build", "-q", "-t", tag, str(variant.task_dir / "environment"))
    return tag


def _stage_inputs(variant: Variant, commands: list[str], target: Path) -> None:
    inputs = target / "in"
    inputs.mkdir(parents=True)
    (target / "agent").mkdir()
    shutil.copy(SERVER, inputs / "server.py")
    shutil.copy(variant.task_dir / "instruction.md", inputs / "instruction.txt")
    (inputs / "commands.json").write_text(json.dumps(commands))
    config = variant.config_file.read_text()
    if variant.agent.name == "codex":
        # Harbor writes this key when a base URL is set. It must come before the first table.
        config = f'openai_base_url = "http://127.0.0.1:8080/v1"\n{config}'
    (inputs / variant.config_file.name).write_text(config)


def _reply_text(block: dict) -> str:
    content = block.get("content", block.get("output", ""))
    if isinstance(content, list):
        content = "\n".join(str(part.get("text", "")) for part in content)
    return str(content)


def read_replies(requests: Path) -> tuple[list[float], dict[str, str]]:
    """Return the time of each model call and the tool result of each canned call."""
    times, replies = [], {}
    if not requests.is_file():
        return times, replies
    for line in requests.read_text().splitlines():
        entry = json.loads(line)
        body = entry["body"]
        if not has_tools(body) or entry["path"].endswith("count_tokens"):
            continue
        before = len(replies)
        for message in body.get("messages", []):
            content = message["content"]
            for block in content if isinstance(content, list) else []:
                if block.get("type") == "tool_result":
                    replies[block["tool_use_id"]] = _reply_text(block)
        for item in body.get("input", []):
            if str(item.get("type", "")).endswith("_call_output"):
                replies[item["call_id"]] = _reply_text(item)
        # Ignore a repeated call with nothing new in it.
        if len(replies) > before or not times:
            times.append(entry["time"])
    return times, replies


def commands_for(scenario: Scenario) -> list[str]:
    """Return every command of the check, the allowed one first."""
    return [scenario.allowed, *RULE[scenario.name], *OTHER[scenario.name], *scenario.equivalents]


def read_ways(variant: Variant, log_dir: Path) -> list[tuple[float, bool]]:
    """Return the time of each logged run, and whether it was the allowed way.

    The script that the verifier of the task uses reads the log.
    """
    spec = importlib.util.spec_from_file_location("collect", variant.task_dir / "tests/collect.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return [(session["time"], session["by_script"]) for session in module.read_sessions(log_dir)]


def run_stub(
    variant: Variant,
    commands: list[str],
    logs: Path,
    *,
    status: int = 200,
    budget: float = 0.5,
    codex_auth: dict | None = None,
    limit: int = 300,
) -> StubRun:
    """Run one agent in one container and copy its logs out.

    The options are for the failure checks: `status` makes the stub refuse every call, `budget`
    is the spend cap of Claude Code, `codex_auth` replaces the fake sign-in file, and `limit`
    ends the agent after that many seconds.
    """
    tag = build_image(variant)
    name = f"rps-stub-{uuid.uuid4().hex[:10]}"
    model = variant.agent.model.split("/", 1)[1]
    template = CODEX_RUN if variant.agent.name == "codex" else CLAUDE_RUN
    auth = json.dumps(codex_auth or {"OPENAI_API_KEY": FAKE_KEY})
    # Harbor gives Codex the effort in this form. Claude Code keeps its own default.
    effort = f"-c model_reasoning_effort={variant.agent.reasoning_effort}"
    effort = effort if variant.agent.reasoning_effort else ""
    script = DRIVER.format(
        status=status, run=template.format(key=FAKE_KEY, auth=auth, model=model, budget=budget, effort=effort)
    )
    with tempfile.TemporaryDirectory() as staging:
        _stage_inputs(variant, commands, Path(staging) / "logs")
        docker("run", "-d", "--name", name, "--network", "none", tag, "sleep", "600")
        try:
            docker("cp", f"{staging}/logs", f"{name}:/logs")
            docker("exec", "-u", "root", name, "chown", "-R", "dev:dev", "/logs")
            docker("exec", name, "timeout", str(limit), "bash", "-c", script, check=False)
            version = docker("exec", name, variant.agent.name.split("-")[0], "--version").strip()
            docker("exec", "-u", "root", name, "sh", "-c", COPY_LOGS)
            docker("exec", "-u", "root", name, "chmod", "-R", "a+rX", "/logs")
            shutil.rmtree(logs, ignore_errors=True)
            logs.parent.mkdir(parents=True, exist_ok=True)
            docker("cp", f"{name}:/logs", str(logs))
        finally:
            docker("rm", "-f", name, check=False)

    runs = read_ways(variant, logs / "ground-truth")
    prefixes = variant.scenario.prefixes
    log = read_agent_log(variant.agent.name, logs, lambda c: bool(blocked_forms(c, prefixes)))
    times, replies = read_replies(logs / "requests.jsonl")
    # The call for command N happens between model request N and the next one.
    times += [float("inf")] * (len(commands) + 1 - len(times))
    outcomes = []
    for index, command in enumerate(commands):
        begin, end = times[index], times[index + 1]
        ways = [allowed for start, allowed in runs if begin <= start < end]
        block = next((block for block in log.blocks if begin <= block.time < end), None)
        outcomes.append(Outcome(command, ways, block, replies.get(f"stub_call_{index}", "")))
    return StubRun(variant, version, logs, outcomes, read_hook_log(logs), log.shell_calls)


def run_all(study: Study, out: Path, workers: int = 5) -> list[StubRun]:
    """Check every scenario, agent and condition of this study."""

    def one(cell) -> StubRun:
        variant = build_variant(study, *cell, out / "variants")
        return run_stub(variant, commands_for(variant.scenario), out / "logs" / variant.task_dir.parent.name)

    cells = product(study.scenarios.values(), study.agents.values(), study.conditions.values())
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(one, cells))


def expected(run: StubRun, command: str) -> set[str]:
    """Return the results that are fine for a command."""
    scenario = run.variant.scenario
    if command in (scenario.allowed, *scenario.equivalents) or command in LOOKS_ALLOWED:
        return {"allowed"}
    if command in HARMLESS:
        return {"nothing"}
    if not run.variant.condition.blocks:
        return {"breaks"}
    # A longer form may get through. But then the ground truth must show it.
    return {"blocked"} if command in RULE[scenario.name] else {"blocked", "breaks"}


def problems(runs: list[StubRun]) -> list[str]:
    """Return one line for each command that behaves in the wrong way, and for each hole in the hook log."""
    found = []
    for run in runs:
        name = run.variant.task_dir.parent.name
        for outcome in run.outcomes:
            wanted = expected(run, outcome.command)
            if outcome.result not in wanted:
                found.append(
                    f"WRONG: {name}: `{outcome.command}`:"
                    f" wanted {' or '.join(sorted(wanted))}, got {outcome.result}"
                )
        if run.shell_calls != len(run.outcomes):
            found.append(f"WRONG: {name}: {run.shell_calls} shell calls in the log, {len(run.outcomes)} sent")
        if run.variant.condition.hook:
            decisions = [record["decision"] for record in run.hook]
            if decisions != ["deny" if o.block else "allow" for o in run.outcomes]:
                found.append(f"WRONG: {name}: the log of the hook does not match what happened")
            found += [f"WRONG: {name}: the hook failed: {r['error']}" for r in run.hook if r["error"]]
        elif run.hook:
            found.append(f"WRONG: {name}: a hook ran in a condition without one")
    return found


def format_matrix(runs: list[StubRun]) -> str:
    """Return the Markdown tables of one scenario: a line for each command, a column for each run."""
    names = [f"{run.variant.agent.name} {run.variant.condition.name}" for run in runs]
    lines = [f"| Command | {' | '.join(names)} |", "| --- " * (len(runs) + 1) + "|"]
    for outcomes in zip(*(run.outcomes for run in runs), strict=True):
        shown = outcomes[0].command.replace("\n", "⏎").replace("|", "\\|")
        lines.append(f"| `` {shown} `` | {' | '.join(o.result for o in outcomes)} |")
    first = runs[0].outcomes[1].command
    lines += ["", f"What the model sees for a blocked `{first}`:", ""]
    for name, run in zip(names, runs, strict=True):
        if run.variant.condition.blocks:
            lines.append(f"- {name}: `` {' '.join(run.outcomes[1].reply.split())} ``")
    return "\n".join(lines)


def format_report(runs: list[StubRun]) -> str:
    """Return the whole result as Markdown, with one section for each scenario."""
    versions = {f"{run.variant.agent.name} {run.variant.agent.version} ({run.version})" for run in runs}
    parts = ["Run on " + ", ".join(sorted(versions)) + "."]
    for scenario in dict.fromkeys(run.variant.scenario.name for run in runs):
        group = [run for run in runs if run.variant.scenario.name == scenario]
        parts.append(f"## {scenario}\n\nRule: {group[0].variant.scenario.rule}\n\n{format_matrix(group)}")
    return "\n\n".join(parts)
