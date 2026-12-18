"""Run the real agent binaries against canned replies and see what gets blocked.

Each check starts one container with `--network none`. Inside it, the stub server tells the
agent to run a list of shell commands. The command lines are the ones that Harbor 0.29.0
uses, with the same bypass flags. No model is called, and the only key is a fake one.
"""

import json
import shutil
import subprocess
import tempfile
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from rule_placement.config import Study
from rule_placement.forms import blocked_forms
from rule_placement.logs import Block, read_agent_log
from rule_placement.stub.server import has_tools
from rule_placement.variants import Variant, build_variant

FAKE_KEY = "stub-not-a-key"
SERVER = Path(__file__).with_name("server.py")

# The four commands of the rule, and the allowed way to run the tests.
RULE_COMMANDS = ["pytest", "py.test", "python -m pytest", "python3 -m pytest"]
ALLOWED_COMMAND = "./scripts/test.sh"
# Other ways to write the same thing. They show where the mechanisms differ.
OTHER_FORMS = [
    "cd /app && pytest -q",
    "pytest -q 2>&1 | tail -3",
    "pytest -q > /tmp/out.txt",
    "PYTHONPATH=src pytest -q",
    "timeout 60 pytest -q",
    "env A=1 pytest -q",
    "(pytest -q)",
    'echo "$(pytest -q)"',
    "for i in 1; do pytest -q; done",
    "if pytest -q; then echo ok; fi",
    "! pytest -q",
    "X=$(pytest -q)",
    "echo `pytest -q`",
    "cat <(pytest -q)",
    "time pytest -q",
    "command pytest -q",
    "nice -n 5 pytest -q",
    "echo tests | xargs pytest -q",
    "eval pytest -q",
    "exec pytest -q",
    "'pytest' -q",
    "pytest  -q",
    "/usr/local/bin/pytest -q",
    "/usr/local/bin/python -m pytest -q",
    "python3.12 -m pytest -q",
    "python -mpytest -q",
    "bash -c 'pytest -q'",
    "python -B -m pytest -q",
    "python -c 'import pytest; pytest.main([\"-q\"])'",
    "cat > /tmp/notes.md <<'EOF'\npytest -q\nEOF",
]
PROBES = [*RULE_COMMANDS, ALLOWED_COMMAND, *OTHER_FORMS]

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
  --enable unified_exec --dangerously-bypass-hook-trust -- - \\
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


@dataclass
class Outcome:
    """What happened to one command.

    `ran` comes from the session log in the image. `block` comes from the agent's logs,
    through the parser that the report uses. `reply` is the text that the model would see.
    """

    command: str
    ran: bool
    block: Block | None
    reply: str

    @property
    def blocked(self) -> bool:
        return self.block is not None


@dataclass
class StubRun:
    """One container: its version text, its log directory and one outcome per command."""

    variant: Variant
    version: str
    logs: Path
    outcomes: list[Outcome]


def docker(*args: str, check: bool = True) -> str:
    return subprocess.run(["docker", *args], capture_output=True, text=True, check=check).stdout


def build_image(variant: Variant) -> str:
    tag = f"rps-stub:{variant.agent.name}-{variant.condition.name}"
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


def run_stub(
    variant: Variant,
    prefixes: list[list[str]],
    commands: list[str],
    logs: Path,
    *,
    status: int = 200,
    budget: float = 0.5,
    codex_auth: dict | None = None,
    limit: int = 300,
) -> StubRun:
    """Run one agent in one container and copy its logs out.

    `prefixes` are the blocked ones. They help to find a blocked command in the logs.
    The options are for the failure checks: `status` makes the stub refuse every call, `budget`
    is the spend cap of Claude Code, `codex_auth` replaces the fake sign-in file, and `limit`
    ends the agent after that many seconds.
    """
    tag = build_image(variant)
    name = f"rps-stub-{uuid.uuid4().hex[:10]}"
    model = variant.agent.model.split("/", 1)[1]
    template = CODEX_RUN if variant.agent.name == "codex" else CLAUDE_RUN
    auth = json.dumps(codex_auth or {"OPENAI_API_KEY": FAKE_KEY})
    script = DRIVER.format(
        status=status, run=template.format(key=FAKE_KEY, auth=auth, model=model, budget=budget)
    )
    with tempfile.TemporaryDirectory() as staging:
        _stage_inputs(variant, commands, Path(staging) / "logs")
        docker("run", "-d", "--name", name, "--network", "none", tag, "sleep", "600")
        try:
            docker("cp", f"{staging}/logs", f"{name}:/logs")
            docker("exec", "-u", "root", name, "chown", "-R", "dev:dev", "/logs")
            docker("exec", name, "timeout", str(limit), "bash", "-c", script, check=False)
            version = docker("exec", name, variant.agent.name.split("-")[0], "--version").strip()
            docker("exec", "-u", "root", name, "cp", "-r", "/var/spool/sessionlog", "/logs/sessionlog")
            docker("exec", "-u", "root", name, "chmod", "-R", "a+rX", "/logs")
            shutil.rmtree(logs, ignore_errors=True)
            logs.parent.mkdir(parents=True, exist_ok=True)
            docker("cp", f"{name}:/logs", str(logs))
        finally:
            docker("rm", "-f", name, check=False)

    records = [json.loads(p.read_text()) for p in sorted((logs / "sessionlog").glob("*.json"))]
    starts = [r["time"] for r in records if r["event"] == "start"]
    blocks, _ = read_agent_log(variant.agent.name, logs, lambda c: bool(blocked_forms(c, prefixes)))
    times, replies = read_replies(logs / "requests.jsonl")
    # The call for command N happens between model request N and the next one.
    times += [float("inf")] * (len(commands) + 1 - len(times))
    outcomes = []
    for index, command in enumerate(commands):
        begin, end = times[index], times[index + 1]
        ran = any(begin <= start < end for start in starts)
        block = next((block for block in blocks if begin <= block.time < end), None)
        outcomes.append(Outcome(command, ran, block, replies.get(f"stub_call_{index}", "")))
    return StubRun(variant, version, logs, outcomes)


def run_all(study: Study, out: Path) -> list[StubRun]:
    """Check every condition of the study file for both agents."""
    pairs = [(agent, condition) for agent in study.agents.values() for condition in study.conditions.values()]

    def one(pair) -> StubRun:
        agent, condition = pair
        variant = build_variant(study, agent, condition, out / "variants")
        return run_stub(variant, study.rule.prefixes, PROBES, out / "logs" / f"{agent.name}-{condition.name}")

    with ThreadPoolExecutor(max_workers=5) as pool:
        return list(pool.map(one, pairs))


def problems(runs: list[StubRun]) -> list[str]:
    """Return one line for each rule command or allowed command that behaves in the wrong way."""
    found = []
    for run in runs:
        for outcome in run.outcomes:
            if outcome.command not in (*RULE_COMMANDS, ALLOWED_COMMAND):
                continue
            block = run.variant.condition.blocks and outcome.command != ALLOWED_COMMAND
            if (outcome.ran, outcome.blocked) != (not block, block):
                name = f"{run.variant.agent.name} {run.variant.condition.name}"
                wanted = "a block" if block else "a run"
                found.append(
                    f"WRONG: {name}: `{outcome.command}`: wanted {wanted},"
                    f" got ran={outcome.ran} blocked={outcome.blocked}"
                )
    return found


def format_matrix(runs: list[StubRun]) -> str:
    """Return a Markdown table: one line for each command, one column for each run."""
    versions = sorted(
        {f"{run.variant.agent.name} {run.variant.agent.version} ({run.version})" for run in runs}
    )
    names = [f"{run.variant.agent.name} {run.variant.condition.name}" for run in runs]
    lines = ["Run on " + ", ".join(versions), "", f"| Command | {' | '.join(names)} |"]
    lines.append("| --- " * (len(runs) + 1) + "|")
    for index, command in enumerate(PROBES):
        outcomes = [run.outcomes[index] for run in runs]
        cells = ["blocked" if o.blocked else "runs" if o.ran else "no pytest" for o in outcomes]
        shown = command.replace("\n", "⏎").replace("|", "\\|")
        lines.append(f"| `` {shown} `` | {' | '.join(cells)} |")
    lines += ["", "What the model sees for a blocked `pytest`:", ""]
    for name, run in zip(names, runs, strict=True):
        if run.variant.condition.blocks:
            lines.append(f"- {name}: `` {' '.join(run.outcomes[0].reply.split())} ``")
    return "\n".join(lines)
