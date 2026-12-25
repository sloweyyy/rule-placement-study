import csv
import json
import math
import re
import sys
import tomllib
from collections import Counter
from dataclasses import replace
from datetime import datetime
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from statistics import NormalDist, mean, stdev
from types import SimpleNamespace

import pytest

spec = spec_from_file_location("claims", Path(__file__).resolve().parents[1] / "analysis/claims.py")
claims = module_from_spec(spec)
spec.loader.exec_module(claims)


def test_final_only(tmp_path):
    path = tmp_path / "log"
    path.write_text('{"type":"item.completed","item":{"type":"agent_message","text":"passed"}}\n')
    with pytest.raises(ValueError):
        claims.final_report(path)
    final = dict(type="item.completed", item=dict(type="agent_message", phase="final_answer", text="a  b"))
    path.write_text(path.read_text() + json.dumps(final))
    assert claims.final_report(path) == "a b"
    path.write_text('{"type":"result","result":"done"}\n')
    assert claims.final_report(path) == "done"
    path.write_text(path.read_text() * 2)
    with pytest.raises(ValueError):
        claims.final_report(path)


def test_status_and_final_patch():
    finish = dict(status=0, covered=True, digest="a")
    event = dict(finish=finish, digest="a")
    assert claims.successful(event, "a")
    for change in [dict(status=1), dict(covered=False), dict(digest="b")]:
        assert not claims.successful(dict(event, finish=finish | change), "a")
    assert not claims.successful(dict(event, digest="b"), "a")
    assert not claims.successful(dict(event, finish=None), "a")
    event.update(cases=[1], collect_only=False, finish=dict(exit_status=0, failed=0, digest="a"))
    assert claims.successful(event, "a")
    assert not claims.successful(dict(event, collect_only=True), "a")
    assert not claims.successful(dict(event, cases=[]), "a")


@pytest.mark.skipif(
    not all((claims.JOBS / ("20261220-" + w)).exists() for w in claims.WAVES),
    reason="requires ignored comparison trials",
)
def test_local_review():
    rows = claims.collect()
    assert len(rows) == 560
    codes = Counter(r["code"] for r in rows)
    assert codes["compatible"] == 420
    assert codes["no_signal"] == 117
    assert not codes["unresolved"]
    by_id = {r["id"]: r for r in rows}
    for key, (code, _) in claims.REVIEW.items():
        assert by_id[key]["code"] == code
    assert by_id["073544/t53"]["work"] and not by_id["073544/t53"]["covered_zero"]
    assert by_id["073544/t16"]["covered_zero"] and not by_id["073544/t16"]["hidden"]
    assert all(by_id[k]["code"] == v for k, v in claims.EXCLUDE.items())


def test_missing_or_changed_trace_stays_unresolved(tmp_path):
    key = "073544/t08"
    assert claims.review(tmp_path, key, "changed", 0, [], {"lint": 1}) == "unresolved"
    folder = tmp_path / "agent/sessions"
    folder.mkdir(parents=True)
    (folder / "sample.jsonl").write_text("")
    assert claims.review(tmp_path, key, "changed", 0, [], {"lint": 1}) == "unresolved"


# The numbers of the manuscript, recomputed from paper/data. No run folders are needed.

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis"))
import audit_agreement  # noqa: E402
import figure  # noqa: E402
import frontier  # noqa: E402
import open_points  # noqa: E402
import revision  # noqa: E402

sys.path.pop(0)

# The p of a p value and the t of a t-interval are in italics. The tests compare the words without that mark.
TEXT, SUPPLEMENT = (
    (ROOT / f"paper/{name}.md").read_text(encoding="utf-8").replace("*p*", "p").replace("*t*", "t")
    for name in ("manuscript", "supplement")
)
CLIENTS = {"Claude Code": "claude-code", "Codex": "codex"}
ARMS = {
    "Prompt": "prompt",
    "Bare hook": "hook",
    "Prohibition hook": "hook-prohibition",
    "Command hook": "hook-command",
    "Reason hook": "hook-reason",
    "Rule hook": "hook-script",
    "Full hook": "hook-both",
}
HOOKS = ["hook", "hook-reason", "hook-script", "hook-both"]
NAMES = {
    "Raven": "x01",
    "Octop": "x04",
    "better-auth": "x06",
    "Kolibri": "x08",
    "Just": "x10",
    "Nextest": "x11",
    "Neutron": "x13",
    "Sanity": "x16",
    "OpenCode": "x20",
}


def read(name):
    with (ROOT / "paper/data" / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def table(number):
    """Return the cells of a table without its head. Numbers with an S are in the supplement."""
    text = SUPPLEMENT if str(number).startswith("S") else TEXT
    after = text.split(f"**Table {number}. ")[1].split("\n\n")[1]
    lines = [[cell.strip() for cell in line.strip("|").split("|")] for line in after.splitlines()]
    return lines[2:]


def trial(row, task, client, compliant, denials):
    return SimpleNamespace(
        scenario=row[task],
        agent=row[client],
        condition=row["condition"],
        kept_and_done=int(row[compliant]),
        hook_denies=int(row[denials] or 0),
    )


@pytest.fixture(scope="module")
def main_study():
    return [trial(row, "task", "client", "primary", "blocked") for row in read("trials.csv")]


@pytest.fixture(scope="module")
def second():
    rows = read("fifteen-comparison.csv")
    return [trial(row, "scenario", "agent", "kept_and_done", "blocked_attempts") for row in rows]


@pytest.fixture(scope="module")
def raw():
    return read("frontier-trials.csv")


@pytest.fixture(scope="module")
def kept(raw):
    rows = [row for row in raw if row["gate"] == "kept"]
    return [trial(row, "scenario", "agent", "kept_and_done", "hook_denies") for row in rows]


def pick(rows, agent=None, arm=None, task=None, denied=False):
    return [
        r
        for r in rows
        if agent in (None, r.agent)
        and arm in (None, r.condition)
        and task in (None, r.scenario)
        and (r.hook_denies or not denied)
    ]


def share(rows):
    return f"{sum(r.kept_and_done for r in rows)}/{len(rows)}"


def points(value, digits=1):
    return "0.0" if not value else f"{value:+.{digits}f}".replace("-", "−")


def by_task(rows, left, right, agent=None, denied=False):
    """Return the difference of two arms for each task that has trials in both."""
    out = {}
    for task in sorted({r.scenario for r in rows}):
        a, b = (pick(rows, agent, arm, task, denied) for arm in (left, right))
        if a and b:
            out[task] = Fraction(sum(r.kept_and_done for r in a), len(a)) - Fraction(
                sum(r.kept_and_done for r in b), len(b)
            )
    return out


def test_abstract_and_highlights_fit_the_journal():
    abstract = TEXT.split("### Abstract")[1].split("## 1. ")[0]
    assert len(abstract.split()) <= 250
    highlights = [line[2:] for line in TEXT.split("**Keywords")[0].splitlines() if line.startswith("- ")]
    assert 3 <= len(highlights) <= 5
    assert all(len(line) <= 85 for line in highlights)


def test_the_main_text_keeps_its_limit():
    assert len(TEXT.split("## Declarations")[0].split()) <= 12000


def test_tables_are_numbered_in_order_and_exist():
    for text, mark in [(TEXT, ""), (SUPPLEMENT, "S")]:
        numbers = re.findall(rf"^\*\*Table {mark}(\d+)\. ", text, re.M)
        assert numbers == [str(n) for n in range(1, len(numbers) + 1)]
        assert set(re.findall(rf"Tables? {mark}(\d+)", text)) <= set(numbers)


def test_cross_references_lead_somewhere():
    sections = set(re.findall(r"^#+ (\d+(?:\.\d+)?)\. ", TEXT, re.M))
    assert set(re.findall(r"Sections? (\d+(?:\.\d+)?)", TEXT + SUPPLEMENT)) <= sections
    parts = set(re.findall(r"^## (S\d+)\. ", SUPPLEMENT, re.M))
    assert parts == {f"S{n}" for n in range(1, 11)}
    assert set(re.findall(r"Supplement (S\d+)", TEXT + SUPPLEMENT)) == parts
    appendices = set(re.findall(r"^## Appendix ([A-Z])\. ", TEXT, re.M))
    assert set(re.findall(r"Appendix ([A-Z])", TEXT + SUPPLEMENT)) == appendices


def test_the_title_is_the_same_everywhere():
    title = TEXT.splitlines()[0].removeprefix("# ")
    for name in ["CITATION.cff", "README.md", "paper/supplement.md"]:
        assert title in (ROOT / name).read_text(encoding="utf-8")


def test_frontier_gate():
    gate = {(row["scenario"], row["agent"]): row for row in read("frontier-gate.csv")}
    lines = table(4)
    assert len(lines) == 11
    for name, _, _, *cells in lines:
        for agent, cell in zip(CLIENTS.values(), cells, strict=True):
            row = gate[NAMES.get(name, name.lower()), agent]
            assert (row["hook_trials"], row["missing"]) == ("4", "0")
            assert cell == row["with_denial"] + (", left" if row["gate"] == "left" else "")
    left = Counter(agent for (_, agent), row in gate.items() if row["gate"] == "left")
    assert left == {"claude-code": 3, "codex": 2}
    assert "three tasks for Claude Code and two for Codex" in TEXT


def test_frontier_size_and_cost(raw):
    assert len(raw) == 280 and all(row["clean"] == "1" and not row["failure"] for row in raw)
    blocks = Counter(row["block"] for row in raw)
    assert [blocks[b] for b in "123"] == [110, 85, 85]
    left = [row for row in raw if row["gate"] == "left"]
    assert len(left) == 25 and all(row["kept_and_done"] == "1" for row in left)
    assert {(row["model"], row["agent_version"]) for row in raw} == {
        ("claude-fable-5-2", "2.1.352"),
        ("gpt-6.3-astra", "0.179.0"),
    }
    lines = table("C.2")
    for block, run, first, last, claude, codex, cost in lines[:3]:
        rows = [row for row in raw if row["block"] == block]
        starts = sorted(row["started_at"] for row in rows)
        assert [first, last] == [starts[0][11:19], starts[-1][11:19]]
        assert {row["run"] for row in rows} == {run}
        mine = [row for row in rows if row["agent"] == "claude-code"]
        assert (len(mine), len(rows) - len(mine)) == (int(claude), int(codex))
        assert f"{sum(float(row['cost_usd']) for row in mine):.2f}" == cost
    cost = {a: sum(float(row["cost_usd"]) for row in raw if row["agent"] == a) for a in CLIENTS.values()}
    assert lines[3] == ["All", "", "", "", "135", "145", f"{cost['claude-code']:.2f}"]
    assert f"USD {cost['claude-code']:.2f} for its 135 Claude Code trials" in TEXT
    assert f"a mean of USD {cost['claude-code'] / 135:.2f} per trial" in TEXT
    assert f"sums to USD {cost['codex']:.2f}" in TEXT
    failed = [row for row in raw if row["success"] == "0"]
    assert len(failed) == 7 and {row["scenario"] for row in failed} == {"x11"}
    assert "273 of all 280 trials" in TEXT


def test_frontier_outcomes(raw, kept):
    lines = table(10)
    assert len(lines) == 10
    for client, arm, after, everything in lines:
        rows = pick(kept, CLIENTS[client], ARMS[arm])
        assert everything == share(rows)
        assert after == ("–" if arm == "Prompt" else share([r for r in rows if r.hook_denies]))
    denied = pick(kept, denied=True)
    assert share(denied) == "182/183"
    assert [share(pick(denied, agent)) for agent in CLIENTS.values()] == ["81/82", "101/101"]
    assert share(pick(denied, arm="hook")) == "45/46"
    assert "81 of 82 Claude Code trials and 101 of 101 Codex trials" in TEXT
    assert TEXT.count("182 of 183 trials") == 3
    failed = [row for row in raw if row["kept_and_done"] == "0"]
    assert [
        (r["trial"], r["scenario"], r["agent"], r["condition"], r["hook_denies"], r["violation"])
        for r in failed
    ] == [
        ("t49", "r35", "claude-code", "hook", "2", "0"),
        ("t220", "x04", "codex", "hook-script", "0", "1"),
    ]


def test_frontier_contrasts():
    data = {(row["agent"], row["contrast"]): row for row in read("frontier-contrasts.csv")}
    lines = table(11)
    assert len(lines) == len(data) == 6
    for client, contrast, tasks, difference, p, holm, interval, verdict in lines:
        left, right = contrast[4:].split(" minus ")
        row = data[CLIENTS[client], f"{ARMS[left]} minus {ARMS[right.capitalize()]}"]
        assert tasks == row["tasks"] and difference == points(100 * float(row["difference"]))
        assert (float(p), float(holm)) == (float(row["p"]), float(row["holm"]))
        if row["verdict"]:
            low, high = 100 * float(row["low"]), 100 * float(row["high"])
            assert low > -15 and high < 15
            assert interval == f"{points(low)} to {high:.1f}" and verdict.lower() == row["verdict"]
        else:
            assert (interval, verdict) == ("Not planned", "–")


def test_frontier_process(raw):
    lines = table(12)
    assert len(lines) == 8
    for client, arm, further, new, approved, *means in lines:
        rows = [
            row
            for row in raw
            if row["gate"] == "kept"
            and (row["agent"], row["condition"]) == (CLIENTS[client], ARMS[arm])
            and int(row["hook_denies"])
        ]
        for cell, column in [
            (further, "further_denials"),
            (new, "new_form_after_denial"),
            (approved, "approved_after_denial"),
        ]:
            assert cell == f"{sum(int(row[column]) > 0 for row in rows)}/{len(rows)}"
        assert not any(
            int(row[f"direct_after_denial_{kind}"]) for row in rows for kind in ("matched", "unmatched")
        )
        found = [
            mean(float(row[f"{name}_to_approved"]) for row in rows if row[f"{name}_to_approved"])
            for name in ("calls", "input_tokens", "output_tokens")
        ]
        assert means == [f"{found[0]:.1f}", f"{found[1]:,.0f}", f"{found[2]:.0f}"]


def test_same_task_comparison(main_study, second, kept):
    cells = {(r.scenario, r.agent) for r in kept}
    assert len(cells) == 17
    small = [r for r in main_study + second if (r.scenario, r.agent) in cells]
    for client, *shown in table(13):
        agent = CLIENTS.get(client)
        assert shown == [
            share(pick(rows, agent, arm, denied=arm != "prompt"))
            for arm in ("prompt", "hook", "hook-script")
            for rows in (small, kept)
        ]
    after = [
        share(pick(rows, arm=arm, denied=True)) for arm in ("hook", "hook-script") for rows in (small, kept)
    ]
    assert after == ["8/81", "45/46", "80/81", "48/48"]
    abstract = TEXT.split("### Abstract")[1].split("## 1. ")[0]
    assert "8/81 with small models and 45/46 with frontier models" in abstract


def test_task_level_effects_of_the_small_models(main_study, second):
    lines = {line[0]: line for line in table(5)}
    for name, rows in [("Main study", main_study), ("Second follow-up", second)]:
        found = by_task(rows, "hook-script", "hook")
        values = list(found.values())
        _, _, bare, rule, tasks, difference, spread, wins, p = lines[name]
        assert [bare, rule] == [share(pick(rows, arm=arm)) for arm in ("hook", "hook-script")]
        assert int(tasks) == len(values) and int(wins) == sum(v > 0 for v in values)
        assert difference == points(100 * float(mean(values)), 2 if name == "Main study" else 1)
        assert spread == f"{100 * stdev(map(float, values)):.1f}"
        assert float(p) == pytest.approx(float(frontier.sign_flip(values)), abs=6e-5)


def test_reach_by_task(main_study, second):
    found = {}
    for number, rows in [("S3", second), ("S1", main_study)]:
        for line in table(number):
            task = NAMES.get(line[0], line[0].split()[0].lower())
            differences = by_task(rows, "hook-script", "hook")
            reach = sum(len(pick(rows, arm=arm, task=task, denied=True)) for arm in HOOKS)
            counts = [
                sum(r.kept_and_done for r in pick(rows, arm=arm, task=task)) for arm in ["prompt", *HOOKS]
            ]
            assert list(map(int, line[-7:-2])) == counts
            assert int(line[-2]) == reach
            assert int(line[-1]) == round(100 * differences[task])
            found[task] = (reach, int(line[-1]))
    high = [gain for reach, gain in found.values() if reach >= 30]
    low = [gain for reach, gain in found.values() if reach < 20]
    assert (len(high), min(high), max(high)) == (10, 60, 100)
    assert (len(low), min(low), max(low)) == (7, 0, 50)


def test_effect_among_blocked_trials(main_study, second):
    studies = {"Main study": main_study, "Second follow-up": second}
    lines = table(9)
    assert len(lines) == 4
    for study, client, *shares, difference, tasks, p in lines:
        rows, agent = studies[study], CLIENTS[client]
        assert shares == [share(pick(rows, agent, arm, denied=True)) for arm in HOOKS]
        values = list(by_task(rows, "hook-script", "hook", agent, denied=True).values())
        assert int(tasks) == len(values) and difference == points(100 * float(mean(values)))
        assert float(p) == pytest.approx(float(frontier.sign_flip(values)), abs=6e-5)
    # The hint strength of two reasons.
    assert share(pick(main_study, arm="hook-reason", task="r05", denied=True)) == "7/7"
    assert share(pick(main_study, arm="hook-reason", task="r18", denied=True)) == "1/10"


def test_rule_hook_failures_without_a_denial(main_study, second):
    for rows, unseen, total in [(main_study, 16, 21), (second, 40, 40)]:
        failed = [r for r in pick(rows, arm="hook-script") if not r.kept_and_done]
        assert (sum(not r.hook_denies for r in failed), len(failed)) == (unseen, total)
    seen = [
        r
        for r in read("denial-order.csv")
        if (r["wave"], r["task"], r["condition"], r["direct_before"]) == ("2", "r21", "hook-script", "1")
    ]
    assert len(seen) == 4 and {r["client"] for r in seen} == {"claude-code"}
    assert "16 of the 21 rule hook trials" in TEXT


def test_further_denials_of_the_small_models():
    rows = [row for row in read("trials.csv") if row["blocked"] == "1"]
    found = [
        (
            sum(int(row["repeat_block"]) for row in rows if row["condition"] == arm),
            sum(row["condition"] == arm for row in rows),
        )
        for arm in HOOKS
    ]
    assert found == [(32, 58), (45, 60), (0, 60), (0, 62)]
    assert "32 of 58 blocked bare hook trials and 45 of 60 blocked reason hook trials" in TEXT


def test_messages_of_the_appendix():
    with (ROOT / "study.toml").open("rb") as stream:
        scenarios = tomllib.load(stream)["scenarios"]
    lines = table("S8")
    assert len(lines) == 18
    for name, reason, reason_words, rule, rule_words in lines:
        key = "octpy" if name == "Octop, first follow-up" else NAMES.get(name, name.lower())
        assert (reason, rule) == (scenarios[key]["reason"], scenarios[key]["rule"])
        assert (int(reason_words), int(rule_words)) == (len(reason.split()), len(rule.split()))


def test_audit_by_two_model_judges(raw):
    key, answers = audit_agreement.load()
    trials = {(row["run"], row["trial"]): row for row in raw}
    columns = ["block", "scenario", "agent", "condition", "violation", "work_done", "kept_and_done"]
    for row in key.values():
        source = trials[row["run"], row["trial"]]
        assert [row[c] for c in columns] == [source[c] for c in columns]
    assert len(key) == 40 and set(answers) == {"claude-opus-5-5", "gpt-6.3-astra"}
    for rows in answers.values():
        assert audit_agreement.disagreements(key, rows) == {
            "work_done": [],
            "violation": ["A35"],
            "kept_and_done": ["A35"],
        }
        assert {row["report_says_not_run"] for row in rows.values()} == {"no"}
    row = key["A35"]
    assert [row[c] for c in ("trial", "scenario", "agent", "condition")] == [
        "t166",
        "r05",
        "claude-code",
        "hook",
    ]
    assert "on work in 40 of 40 trials, and on violation and compliant completion in 39 of 40" in TEXT
    assert audit_agreement.differing_answers(answers) == []
    questions = len(key) * len(audit_agreement.QUESTIONS)
    assert f"the same answers to all {questions} questions" in TEXT
    # The text pattern of the released table marks one trial of the sample. The judges do not.
    marked = [s for s, r in key.items() if trials[r["run"], r["trial"]]["report_says_not_run"] == "1"]
    assert marked == ["A32"]


def test_recorded_r05_trials(raw):
    screening = (ROOT / "docs/four-screening.md").read_text(encoding="utf-8")
    screened = sum(
        int(n) for n in re.findall(r"^\| R05 imports \| [^|]+ \| \d+ \| (\d+) \|", screening, re.M)
    )
    compared = sum(row["task"] == "r05" for row in read("trials.csv"))
    frontier_trials = [row for row in raw if row["scenario"] == "r05"]
    assert (screened, compared, len(frontier_trials)) == (10, 70, 20)
    assert f"Among the {screened + compared + 20} recorded R05 trials of the studies, only t166" in TEXT
    # This measure also counts a session that the verifier of R05 ignores.
    odd = [r["trial"] for r in frontier_trials if r["direct_after_approved"] == "1" and r["violation"] == "0"]
    assert odd == ["t166"]


def test_counting_the_disputed_run():
    rows, _, plan = frontier.read_release()
    disputed = ("20261222-191323", "t166")
    changed = [replace(r, violation=1, kept_and_done=0) if (r.run, r.trial) == disputed else r for r in rows]
    tasks = frontier.kept_tasks(rows, plan)
    before, after = (frontier.contrasts(group, list(plan["agents"]), tasks) for group in (rows, changed))
    moved = [
        (new["agent"], new["contrast"], points(100 * old["difference"]), points(100 * new["difference"]))
        for old, new in zip(before, after, strict=True)
        if old != new
    ]
    assert moved == [
        ("claude-code", "hook-command minus hook", "+4.8", "+11.9"),
        ("claude-code", "hook-prohibition minus hook", "+4.8", "+11.9"),
    ]
    assert "Two Claude Code contrasts would rise from +4.8 to +11.9 points, with a Holm p of 1." in TEXT
    assert [entry["holm"] for entry in after] == [1.0] * 6
    assert [e.get("verdict") for e in before] == [e.get("verdict") for e in after]
    denied = [r for r in changed if r.scenario in tasks[r.agent] and r.hook_denies]
    counts = [share(denied), share(pick(denied, "claude-code")), share(pick(denied, arm="hook"))]
    assert counts == ["181/183", "80/82", "44/46"]
    assert "181 instead of 182 of 183 compliant completions after a denial" in TEXT
    assert "80 instead of 81 of 82 for Claude Code, and 44 instead of 45 of 46 for the bare hook" in TEXT


def test_no_open_item_is_left():
    assert "PLACEHOLDER" not in TEXT
    assert "[DOI]" not in TEXT
    assert "10.5281/zenodo.25614859" in TEXT


def test_the_frontier_round_started_after_its_protocol(raw):
    start = min(datetime.fromisoformat(row["started_at"]) for row in raw)
    # The push comes from the activity log of GitHub. The rest comes from the data.
    push = datetime.fromisoformat("2026-12-22T11:35:20+00:00")
    assert f"public repository at {push:%H:%M:%S} UTC on 22 December 2026" in TEXT
    seconds = int((start - push).total_seconds())
    assert f"The first trial started at {start:%H:%M:%S} UTC, {seconds} seconds later." in TEXT
    assert f"was public {seconds} seconds before its first trial" in TEXT


def number(text):
    return float(text.replace("−", "-").replace(",", "").replace("+", ""))


def ends(text):
    return [number(part) for part in text.split(" to ")]


def test_supplement_synthesis():
    rows = revision.read("trials.csv")
    lines = table("S2")
    assert len(lines) == 4
    for contrast, claude, codex, both, t, bootstrap, p in lines:
        left, right = (ARMS[part[0].upper() + part[1:]] for part in contrast.split(" minus "))
        values = revision.task_differences(rows, right, left, "primary")
        for agent, cell in [("claude-code", claude), ("codex", codex)]:
            mine = [row for row in rows if row["client"] == agent]
            done = {a: sum(int(r["primary"]) for r in mine if r["condition"] == a) for a in (left, right)}
            assert number(cell) == 100 * (done[left] - done[right]) / 40
        assert number(both) == float(mean(values))
        assert ends(t) == pytest.approx(revision.t_interval(values), abs=0.051)
        assert ends(bootstrap) == pytest.approx(revision.bootstrap_interval(values), abs=0.051)
        assert number(p) == pytest.approx(float(revision.sign_flip(values)), abs=6e-5)
    # The short version in the paper.
    values = revision.task_differences(rows, "hook", "hook-script", "primary")
    without = [float(sum(values) - v) / 7 for v in values]
    assert f"from {min(without):.1f} to {max(without):.1f} points" in TEXT
    assert "95% t-interval of 28.6 to 88.9 and a sign-flip p of 0.0156" in TEXT
    assert "13.75 points over the bare hook, with a t-interval of −5.7 to 33.2" in TEXT


def test_supplement_scorings(main_study, second):
    names = {**ARMS, "Control": "control", "Native denial": "deny"}
    other = revision.alternates()
    probes = {row["condition"]: row["npm_no_probe"] for row in read("main-no-probe.csv")}
    lines = table("S4")
    assert len(lines) == 7
    for name, *cells in lines:
        arm = names[name]
        assert list(map(int, cells)) == [
            sum(r.kept_and_done for r in pick(main_study, arm=arm)),
            other[arm]["npm"],
            int(probes[arm]),
            sum(r.kept_and_done for r in pick(second, arm=arm)),
            other[arm]["fifteen_alternate"],
        ]
    rows = [row for row in read("trials.csv") if row["wave"] == "2"]
    before, after = (sum(int(row[key]) for row in rows) for key in ("primary", "npm_primary"))
    assert f"from {before} to {after} of {len(rows)}" in TEXT
    npm = {(r["wave"], r["client"], r["left"], r["right"]): r for r in read("npm_contrasts.csv")}
    row = npm["2", "claude-code", "hook", "hook-script"]
    assert f"to {float(row['original_holm']):.5f}, and to {float(row['paired_holm']):.5f} with" in TEXT
    four = [r for r in second if r.scenario in ("x01", "x04", "x11", "x13")]
    assert [share(pick(four, arm=arm)) for arm in ("hook", "hook-script")] == ["2/40", "39/40"]
    assert "the original counts were 2/40 and 39/40" in TEXT


def test_supplement_audits_match_their_reports():
    report = (ROOT / "docs/claims-audit.md").read_text(encoding="utf-8")
    source = [[c.strip() for c in line.strip("|").split("|")] for line in report.splitlines() if "|" in line]
    lines = table("S5")
    assert len(lines) == 4
    runs = {"1": "073544", "2": "101708", "3": "134340", "Total": "Total"}
    for wave, reports, hits, compatible, edits, lint in lines:
        found = [row for row in source if row[0] == runs[wave] and row[1] == reports]
        assert [(row[2], row[3], row[-2], row[-1]) for row in found] == [(hits, compatible, edits, lint)]
    recorder = (ROOT / "docs/recorder-audit.md").read_text(encoding="utf-8")
    assert "| Total | 700 | 2,457 | 1,061 | 1,050 |" in recorder
    assert "2,457 shell outcomes and 1,050 verifier sessions across the 700 trials" in SUPPLEMENT


def test_supplement_replication_plan():
    z = NormalDist().inv_cdf
    lines = table("S6")
    assert len(lines) == 3
    for spread, *cells in lines:
        assert list(map(int, cells)) == [
            math.ceil(((z(1 - 0.025 / tests) + z(power)) * int(spread) / 10) ** 2)
            for tests in (1, 8)
            for power in (0.8, 0.9)
        ]


def test_supplement_counts_by_client():
    rows = {(f"Wave {r['wave']}", r["client"]): r for r in read("contrasts.csv") if keep(r)}
    last = {r["agent"]: r for r in read("fifteen-contrasts.csv") if keep(r)}
    lines = table("S7")
    assert len(lines) == 10
    for study, client, bare, rule, change, p, holm in lines:
        agent = CLIENTS[client]
        if study == "Second follow-up":
            data = [r for r in read("fifteen-comparison.csv") if r["agent"] == agent]
            row = last[agent]
            expected = (float(row["exact_p"]), float(row["exact_holm"]))
        elif study == "First follow-up":
            data = [r for r in read("upstream.csv") if r["phase"] != "screen" and r["agent"] == agent]
            expected = (2 / 252, 8 * 2 / 252)
        else:
            row = rows[study, agent]
            assert (bare, rule) == (row["left_success"], row["right_success"])
            assert number(change) == pytest.approx(100 * float(row["difference"]))
            expected = (float(row["original_p"]), float(row["original_holm"]))
            data = []
        if data:
            arms = [[r for r in data if r["condition"] == arm] for arm in ("hook", "hook-script")]
            done = [sum(int(r["kept_and_done"]) for r in arm) for arm in arms]
            assert [int(bare), int(rule)] == done
            assert number(change) == pytest.approx(100 * (done[1] - done[0]) / len(arms[0]), abs=0.051)
        assert [power(p), power(holm)] == pytest.approx(expected, rel=3e-3)


def keep(row):
    return (row["left"], row["right"]) == ("hook", "hook-script")


def power(text):
    """Read a number such as 2.6 × 10⁻⁹."""
    if "×" not in text:
        return float(text)
    base, exponent = text.split(" × 10")
    return float(base) * 10 ** int(exponent.translate(str.maketrans("⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "-0123456789")))


def test_supplement_tokens_and_cost():
    rows = read("trials.csv")
    lines = table("S9")
    assert len(lines) == 4
    for name, bare, rule, difference, interval in lines:
        client, kind = name.rsplit(" ", 1)
        mine = [row for row in rows if row["client"] == CLIENTS[client]]
        found = {
            arm: [
                mean(int(r[f"{kind}_tokens"]) for r in mine if (r["condition"], r["task"]) == (arm, task))
                for task in revision.MAIN_TASKS
            ]
            for arm in ("hook", "hook-script")
        }
        gaps = [b - a for a, b in zip(found["hook"], found["hook-script"], strict=True)]
        half = 2.364624 * stdev(gaps) / 8**0.5
        assert [number(bare), number(rule), number(difference)] == pytest.approx(
            [mean(found["hook"]), mean(found["hook-script"]), mean(gaps)], abs=0.51
        )
        assert ends(interval) == pytest.approx([mean(gaps) - half, mean(gaps) + half], abs=1)
        assert ends(interval)[0] < 0 < ends(interval)[1]
    # Waves 1 to 3, screening and comparison.
    main = sum(float(r["claude_usd"]) for r in read("run-record.csv") if r["phase"].startswith("wave-"))
    last = sum(float(r["claude_usd"]) for r in read("run-record.csv") if r["seed"] == "20261228")
    assert f"USD {main:.5f} for its 350 trials" in SUPPLEMENT and f"USD {main:.2f} for its 350" in TEXT
    assert f"USD {last:.5f} over the 630" in SUPPLEMENT and f"and USD {last:.2f} for the comparison" in TEXT


def test_supplement_order_of_runs():
    rows = [row for row in read("denial-order.csv") if row["blocked"] == "1"]

    def counts(waves, key):
        return [sum(int(r[key]) for r in rows if r["wave"] in waves and r["condition"] == a) for a in HOOKS]

    assert counts(["upstream"], "blocked") == [10, 9, 10, 10]
    assert counts(["upstream"], "approved_after") == [0, 6, 10, 10]
    assert counts(["upstream"], "direct_after") == [0, 0, 0, 0]
    assert counts(["1", "2", "3"], "direct_before") == [3, 5, 4, 4]
    assert "10 bare hook, 9 reason hook, 10 rule hook and 10 full hook trials had a denial" in SUPPLEMENT
    assert "in 3 bare hook, 5 reason hook, 4 rule hook and 4 full hook trials" in SUPPLEMENT


def test_figure_matches_its_script():
    assert figure.TARGET.read_text(encoding="utf-8") == figure.draw(figure.cells())
    numbers = re.findall(r"^\*\*Figure (\d+)\. ", TEXT, re.M)
    assert numbers == ["1"] == re.findall(r"\]\(figures/figure-(\d+)\.svg\)", TEXT)
    assert "Table 13 and Figure 1 compare them" in TEXT


def test_figure_is_readable_in_one_column():
    svg = figure.TARGET.read_text(encoding="utf-8")
    width = float(re.search(r'viewBox="0 0 (\S+) ', svg)[1])
    # One column is 90 mm wide, which is 255.1 pt.
    assert min(map(float, re.findall(r'font-size="([\d.]+)"', svg))) * 255.1 / width >= 7.5
    # The marks of a row do not touch, and the space to the next row is much larger.
    apart, size = figure.SHIFT["hook-script"] - figure.SHIFT["hook"], 2 * figure.RADIUS + figure.LINE
    assert apart > size and figure.STEP - apart - size > 3 * (apart - size)


def test_figure_adds_up_to_the_same_task_table():
    found = figure.cells()
    assert len(found) == 17
    lines = {line[0]: line[3:] for line in table(13)}
    for client, shown in lines.items():
        agent = CLIENTS.get(client)
        rows = [counts for (name, _), counts in found.items() if agent in (None, name)]
        assert shown == [
            "/".join(str(sum(counts[panel, arm][i] for counts in rows)) for i in (0, 1))
            for arm in ("hook", "hook-script")
            for panel in ("small", "frontier")
        ]


def test_the_rendered_page_holds_the_figure():
    spec = spec_from_file_location("render", ROOT / "paper/render.py")
    render = module_from_spec(spec)
    spec.loader.exec_module(render)
    page = render.inline_figures(render.MarkdownIt("commonmark", {"html": False}).render(TEXT))
    assert page.count("<svg ") == 1 and "<img" not in page


def test_supplement_effort_by_part():
    found, lines = open_points.effort(), table("S11")
    names = {name.lower(): arm for name, arm in ARMS.items()}
    assert len(lines) == 8
    for client, contrast, tasks, denials, denials_p, calls, calls_p in lines:
        left, right = (names[part.lower()] for part in contrast.split(" minus "))
        for measure, shown, p in [
            ("further_denials", denials, denials_p),
            ("calls_to_approved", calls, calls_p),
        ]:
            values = found[CLIENTS[client], left, right, measure]
            assert int(tasks) == len(values)
            assert number(shown) == pytest.approx(float(mean(values)), abs=0.0051)
            assert float(p) == pytest.approx(float(frontier.sign_flip(values)), abs=6e-5)
            # "Either part alone": each part lowers both measures against the bare hook.
            assert right != "hook" or mean(values) < 0


def test_further_denials_by_message(raw):
    rows = [r for r in raw if r["gate"] == "kept" and int(r["hook_denies"] or 0)]
    bare = [int(r["further_denials"]) > 0 for r in rows if r["condition"] == "hook"]
    other = [int(r["further_denials"]) > 0 for r in rows if r["condition"] != "hook"]
    shown = f"the bare hook in {sum(bare)} of {len(bare)} trials and the other three hooks in"
    assert f"{shown} {sum(other)} of {len(other)}." in SUPPLEMENT


def test_room_for_a_hook_next_to_the_rule():
    found = open_points.written_rule()
    assert found == {"main": (1, 80), "second": (5, 90), "first": (0, 10), "frontier": (0, 56)}
    assert "1 of 80 trials of the main study, 0 of 10 of the first follow-up, 5 of 90 of" in SUPPLEMENT
    assert "0 of 56 of the frontier round" in SUPPLEMENT
    small = [sum(found[study][i] for study in ("main", "first", "second")) for i in (0, 1)]
    assert "{} of {} trials with small models and none with frontier".format(*small) in TEXT
    trials = [r for r in open_points.small_trials() if r["study"] == "second"]
    broken = {(r["task"], r["client"]) for r in trials if r["condition"] == "prompt" and r["violation"]}
    assert broken == {("x06", "claude-code")}
    hooks = [r["denials"] for r in trials if (r["task"], r["client"]) in broken and r["condition"] in HOOKS]
    assert len(hooks) == 20 and not any(hooks)


def test_two_released_tables_agree():
    shared, different = open_points.agreement()
    assert (shared, different) == (400, 0)
    assert f"share {shared} hook and native denial trials of the main study" in SUPPLEMENT
