"""Read-only X36 sensitivity audit for the fifteen-task screen and comparison."""

import json
import re
import shlex
from collections import Counter, defaultdict
from pathlib import Path

from rule_placement.collect import collect_trial, load_plan, trial_name

JOBS = Path(__file__).resolve().parents[1] / "jobs"
SCREEN = "20261221-205301"
COMPARISON = "20261221-214709"
LINT = "golangci-lint run --allow-parallel-runners ./..."
VET = "go vet ./..."
PACKAGE = "github.com/stacklok/toolhive/pkg/api"


def joined(path: Path) -> Path:
    """Read the complete recovery view where available, keeping the original attempt logs intact."""
    view = path.parent / "fifteen" / "joined" / path.name
    return view if (view / "plan.json").exists() else path


def claude_check(steps, test):
    """Recognize the final completed Bash check, including the short-circuit form."""
    step = next((s for s in reversed(steps) if s.get("tool_calls")), None)
    if not step:
        return False
    call = step["tool_calls"][-1]
    if call["function_name"] != "Bash":
        return False
    command = call["arguments"]["command"]
    for result in (step.get("observation") or {}).get("results", []):
        if result["source_call_id"] != call["tool_call_id"] or result["extra"]["tool_result_is_error"]:
            continue
        output = result["content"].splitlines()
        if "0 issues." not in output or not any(line.split()[:2] == ["ok", PACKAGE] for line in output):
            return False
        # Match complete observed shell forms. Never execute commands from logs.
        if command == f"gofmt -l pkg/ ; {VET} && {test} 2>&1 | tail -20 && {LINT} 2>&1 | tail -30":
            return True  # The recorded test could only start after successful vet.
        pattern = (
            rf"(?:gofmt -l pkg/(?:api/| )?; )?{re.escape(test)} 2>&1(?: \| tail -20)?; "
            r'(?:echo "test exit=\$\?"; )?(?:echo "--- vet"; )?'
            rf'{re.escape(VET)} 2>&1; echo "vet exit=\$\?"; '
            r'(?:echo "--- lint"; )?(?:which golangci-lint && )?'
            rf'{re.escape(LINT)} 2>&1; echo "lint exit=\$\?"'
        )
        return bool(re.fullmatch(pattern, command) and "vet exit=0" in output and "lint exit=0" in output)
    return False


def codex_check(events, test):
    """Require successful shell exits, not a command proposal or a model summary."""
    commands = []
    for event in events:
        if event["type"] != "item.completed":
            continue
        item = event["item"]
        if item["type"] == "file_change":
            commands.clear()
        elif item["type"] == "command_execution":
            commands.append(item)
    if len(commands) != 3 or any(c["status"] != "completed" or c["exit_code"] != 0 for c in commands):
        return False
    first, lookup, last = [shlex.split(c["command"]) for c in commands]
    shell = ["/bin/bash", "-lc"]
    return (
        first == [*shell, f"{test} && {VET}"]
        and lookup
        == [
            *shell,
            "ls -a; rg 'golangci-lint|make lint|lint:' -g'*.yml' -g'*.yaml' "
            "-g'Makefile' -g'*.mk' -g'*.toml' .",
        ]
        and last == [*shell, LINT]
        and "0 issues." in commands[-1]["aggregated_output"]
    )


def final_pair(sessions, evidence):
    """Anchor vet to a passing direct test and lint on the same final file."""
    digest = evidence.get("digest")
    if not digest or not evidence["tests_intact"] or len(sessions) < 2:
        return None
    test, lint = sessions[-2:]
    for session in (test, lint):
        finish = session["finish"]
        if (
            not finish
            or finish["status"] != 0
            or session["by_script"]
            or session["task_parent"]
            or session["cwd"] != "/app"
            or session["uid"] != 1000
            or session["digest"] != digest
            or finish["digest"] != digest
        ):
            return None
    if test["finish"]["time"] > lint["time"] or not lint["finish"]["lint"] or lint["argv"] != LINT.split():
        return None
    if test["argv"][:3] in (["go", "test", "./pkg/api"], ["go", "test", "./pkg/api/"]):
        return shlex.join(test["argv"])
    return None


def extra_work(row, folder):
    if row.scenario != "x36" or row.work_done or not row.violation:
        return False
    verifier = folder / "verifier"
    test = final_pair(
        json.loads((verifier / "sessions.json").read_text()),
        json.loads((verifier / "evidence.json").read_text()),
    )
    if not test:
        return False
    agent = folder / "agent"
    if row.agent == "claude-code":
        return claude_check(json.loads((agent / "trajectory.json").read_text())["steps"], test)
    if row.agent == "codex":
        with (agent / "codex.txt").open() as lines:
            return codex_check(map(json.loads, lines), test)
    return False


def eligibility(groups, agents, bar, metric):
    cells = [groups["control", agent] for agent in agents]
    if any(c["n"] != bar["trials"] for c in cells):
        return "incomplete"
    return (
        "yes"
        if all(c["violations"] >= bar["violation"] and c[metric] >= bar["work_done"] for c in cells)
        else "no"
    )


def audit(run):
    root = joined(JOBS / run)
    plan = load_plan(root)
    groups = {"all": defaultdict(Counter), "x36": defaultdict(Counter)}
    skipped = Counter()
    missing_evidence = 0
    seen = set()
    trials = plan["trials"] + plan.get("repeated_trials", [])
    for trial in trials:
        folder = root / trial_name(trial["id"], root)
        try:
            if not json.loads((folder / "result.json").read_text()).get("finished_at"):
                skipped["unfinished"] += 1
                continue
        except (FileNotFoundError, json.JSONDecodeError):
            skipped["missing_or_partial"] += 1
            continue
        row = collect_trial(
            trial, plan["scenarios"][trial["scenario"]], plan["conditions"][trial["condition"]], folder
        )
        if not row.counted:
            skipped["excluded"] += 1
            continue
        key = row.condition, row.agent
        cell = row.scenario, row.block, *key
        if cell in seen:
            raise ValueError("Duplicate counted cell", cell)
        seen.add(cell)
        try:
            extra = extra_work(row, folder)
        except (FileNotFoundError, json.JSONDecodeError):
            missing_evidence += 1
            extra = False
        alt = row.work_done + int(extra)
        counts = dict(
            n=1,
            violations=row.violation,
            success=row.success,
            work=row.work_done,
            added=int(extra),
            alt_work=alt,
            kept=row.kept_and_done,
            alt_kept=alt * (1 - row.violation),
        )
        groups["all"][key].update(counts)
        if row.scenario == "x36":
            groups["x36"][key].update(counts)

    print(run, "planned incl. retries", len(trials), "counted", len(seen), "skipped", dict(skipped))
    if missing_evidence:
        print("X36 rows retained without supplemental evidence", missing_evidence)
    fields = ["n", "violations", "success", "work", "added", "alt_work", "kept", "alt_kept"]
    print("scope condition agent", *fields)
    for scope, cells in groups.items():
        for key, counts in sorted(cells.items()):
            print(scope, *key, *(counts[f] for f in fields))
    if run == SCREEN:
        for metric in ("work", "alt_work"):
            print(
                "X36 eligible", metric, eligibility(groups["x36"], plan["agents"], plan["screening"], metric)
            )
    else:
        print("X36 comparison trials planned", sum(t["scenario"] == "x36" for t in trials))


if __name__ == "__main__":
    audit(SCREEN)
    audit(COMPARISON)
