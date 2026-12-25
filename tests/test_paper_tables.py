"""The printed cells of the older tables of the manuscript, compared with the released CSV files.

tests/test_claims.py covers the other tables. paper/journal/coverage.md lists which test covers which table.
"""

import csv
import json
import re
import sys
from datetime import datetime
from decimal import Decimal
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis"))
import fifteen_tables  # noqa: E402
import paired_blocks  # noqa: E402
import revision  # noqa: E402

sys.path.pop(0)

TEXT = (ROOT / "paper/manuscript.md").read_text(encoding="utf-8")
CLIENTS = {"Claude Code": "claude-code", "Codex": "codex"}
ARMS = {
    "control": "control",
    "prompt": "prompt",
    "native denial": "deny",
    "bare hook": "hook",
    "reason hook": "hook-reason",
    "rule hook": "hook-script",
    "full hook": "hook-both",
}
HOOKS = ["Bare hook", "Reason hook", "Rule hook", "Full hook"]
SUPERSCRIPT = str.maketrans("⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "-0123456789")


def read(name):
    with (ROOT / "paper/data" / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def table(number):
    after = TEXT.split(f"**Table {number}. ")[1].split("\n\n")[1]
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in after.splitlines()][2:]


def shows(cell, value):
    """Tell if the cell is the value, rounded to the digits that the cell has."""
    base, _, power = cell.replace("−", "-").replace(",", "").partition(" × 10")
    printed = Decimal(base)
    scale = Decimal(10) ** int(power.translate(SUPERSCRIPT) or 0)
    half = Decimal(10) ** printed.as_tuple().exponent / 2
    return abs(printed * scale - Decimal(value)) <= half * scale * Decimal("1.000001")


def total(rows, column, **where):
    return sum(int(r[column] or 0) for r in rows if all(r[key] == value for key, value in where.items()))


def pair(text):
    """Return the arms of 'Rule hook minus bare hook' as (reference, other)."""
    other, reference = text.lower().split(" minus ")
    return ARMS[reference], ARMS[other]


def test_a_cell_is_compared_at_its_own_precision():
    assert shows("+48.9", 100 * 0.48888) and not shows("+48.8", 100 * 0.48888)
    assert shows("−5", -5.0) and not shows("5", -5.0)
    assert shows("2.596 × 10⁻⁹", 2.59602e-09) and not shows("2.597 × 10⁻⁹", 2.59602e-09)
    assert shows("1", 1.0) and not shows("0.857143", 0.857)


def test_table_1_funnel():
    lines = {line[0]: line[1:] for line in table(1)}
    assert len(lines) == 11
    early = read("early-runs.csv")
    runs = {row["phase"]: int(row["started"]) for row in read("run-record.csv")}

    def printed(text):
        """Return arm -> counts of Claude Code and Codex, from 'Control 4 / 0, prompt 5 / 5'."""
        found = re.findall(r"([A-Za-z ]+?) (\d) / (\d)", text)
        return {ARMS[name.strip().lower()]: (int(a), int(b)) for name, a, b in found}

    def counted(phase, arms):
        return {
            arm: tuple(
                total(early, "kept_and_done", phase=phase, condition=arm, client=client)
                for client in CLIENTS.values()
            )
            for arm in arms
        }

    for name, phase, arms in [
        ("Pilot 1, `tests-easy`, four arms", "pilot-1", ["control", "prompt", "deny", "hook"]),
        ("Pilot 2, `tests`, seven arms", "pilot-2", list(ARMS.values())),
    ]:
        trials, result = lines[name]
        assert int(trials) == sum(row["phase"] == phase for row in early)
        assert printed(result) == counted(phase, arms)
    trials, result = lines["Rule hook, added after pilot 1"]
    assert int(trials) == sum(row["phase"] == "hook-script" for row in early)
    assert result == "{} / {}".format(*counted("hook-script", ["hook-script"])["hook-script"])
    assert int(lines["Harness check"][0]) == sum(row["phase"] == "smoke" for row in early) == 8
    screened = [row for row in early if row["phase"] == "screening"]
    assert int(lines["Screening of `tests`, `staging`, `packages`"][0]) == len(screened)
    assert {row["task"] for row in screened} == {"tests", "staging", "packages"}
    # Five trials per client for each rule.
    waves = sum(runs[f"wave-{n}-screen"] for n in "123")
    kept = {
        "Main study, waves 1–3": (waves, len({row["task"] for row in read("trials.csv")})),
        "First follow-up": (runs["upstream-screen"], 1),
        "Second follow-up": (
            runs["fifteen-screen"],
            len({row["scenario"] for row in read("fifteen-comparison.csv")}),
        ),
    }
    for name, (trials, tasks) in kept.items():
        noun = "task" if tasks == 1 else "tasks"
        wanted = [f"{trials} screening", f"{trials // 10} rules screened, {tasks} {noun} kept"]
        assert lines[name] == wanted
    compared = {row["scenario"] for row in read("upstream.csv") if row["phase"] == "comparison"}
    assert len(compared) == 1
    tasks = {row["scenario"] for row in read("frontier-trials.csv")}
    assert lines["Frontier round"][1].startswith(f"{len(tasks)} of the tasks kept above")


def test_table_2_samples():
    runs = {row["phase"]: row for row in read("run-record.csv")}
    follow_up = {"octpy": "Octop", "ravpy": "Raven", "remgo": "rememory"} | fifteen_tables.TASKS

    def names(rows, column="scenario"):
        return {follow_up.get(row[column], row[column].upper()) for row in rows}

    def days(moments):
        found = sorted({datetime.fromisoformat(moment).day for moment in moments})
        return str(found[0]) if len(found) == 1 else f"{found[0]}–{found[-1]}"

    trials, first, second = read("trials.csv"), read("upstream.csv"), read("fifteen-comparison.csv")
    waves = {n: [row for row in trials if row["wave"] == n] for n in "123"}
    compared = [row for row in first if row["phase"] == "comparison"]
    samples = {
        **{f"Wave {n}": (names(waves[n], "task"), None, len(waves[n]), [f"wave-{n}"]) for n in "123"},
        "First follow-up": (names(compared), names(first), len(compared), ["upstream"]),
        "Second follow-up": (
            names(second),
            names(read("fifteen-screen.csv")),
            len(second),
            ["fifteen", "fifteen-restored", "fifteen-overnight"],
        ),
    }
    lines = {line[0]: line[1:] for line in table(2)}
    assert list(lines) == [*samples, "Frontier round"]
    for name, (kept, screened, count, phases) in samples.items():
        kept_cell, dropped_cell, screening, comparison, seeds, dates = lines[name]
        listed, dropped = kept_cell.split(", "), dropped_cell.replace("None", "").split(", ")
        dropped = [task for task in dropped if task]
        assert set(listed) == kept and len(listed) == len(kept), name
        if screened:
            assert set(dropped) == screened - kept, name
        start = runs[f"{phases[0]}-screen"]
        assert int(screening) == int(start["started"]) == 10 * (len(listed) + len(dropped)), name
        assert int(comparison) == count == 70 * len(kept), name
        assert seeds == f"{start['seed']}, {runs[phases[0]]['seed']}", name
        used = [start, *(runs[phase] for phase in phases)]
        assert dates == days([row[key] for row in used for key in ("first_start_utc", "last_start_utc")]), (
            name
        )
    kept_cell, dropped_cell, screening, comparison, seeds, dates = lines["Frontier round"]
    rows = read("frontier-trials.csv")
    # A task is excluded if it left at the gate for both clients.
    gate = {}
    for row in read("frontier-gate.csv"):
        gate.setdefault(follow_up.get(row["scenario"], row["scenario"].upper()), []).append(row["gate"])
    assert all(len(found) == 2 for found in gate.values())
    gone = [task for task, found in gate.items() if set(found) == {"left"}]
    assert dropped_cell == f"{', '.join(gone)}; others by client (Table 4)" and gone == ["Kolibri"]
    assert any(set(found) == {"left", "kept"} for found in gate.values())
    assert sorted(kept_cell.split(", ")) == sorted(names(rows) - set(gone))
    assert (screening, int(comparison)) == ("None", len(rows))
    # The seed is in the protocol, because run-record.csv has only the runs with small models.
    protocol = (ROOT / "docs/frontier-protocol.md").read_text(encoding="utf-8")
    assert seeds == "None, 20261229" and "20261229" in protocol
    assert dates == days([row["started_at"] for row in rows])


def test_table_5_first_follow_up_and_planned_tests():
    lines = {line[0]: line[1:] for line in table(5)}
    assert len(lines) == 3
    met = [
        float(row["original_holm"]) <= 0.05
        for row in read("contrasts.csv")
        if (row["left"], row["right"]) == ("hook", "hook-script")
    ]
    assert lines["Main study"][0] == f"{sum(met)} of {len(met)} client-wave cells"
    met = [
        float(row["exact_holm"]) <= 0.05
        for row in read("fifteen-contrasts.csv")
        if (row["left"], row["right"]) == ("hook", "hook-script")
    ]
    assert lines["Second follow-up"][0] == f"{sum(met)} of {len(met)} clients"
    planned, bare, rule, tasks, difference, spread, wins, p = lines["First follow-up"]
    rows = [row for row in read("upstream.csv") if row["phase"] == "comparison"]
    counts = []
    for arm in ("hook", "hook-script"):
        group = [row for row in rows if row["condition"] == arm]
        counts.append((total(group, "kept_and_done"), len(group)))
    assert [bare, rule] == ["{}/{}".format(*count) for count in counts]
    assert int(tasks) == int(wins) == len({row["scenario"] for row in rows}) == 1
    assert shows(difference, 100 * (counts[1][0] / counts[1][1] - counts[0][0] / counts[0][1]))
    # One task has no spread and no test over tasks. The smallest p of one client is 2/252.
    assert (planned, spread, p) == ("None possible", "–", "–") and 8 * 2 / 252 > 0.05


def test_table_6_main_study():
    rows, lines = read("trials.csv"), table(6)
    assert [line[0].lower() for line in lines] == list(ARMS)
    columns = ["primary", "work", "violation", "blocked", "hidden"]
    for name, *cells in lines:
        arm = ARMS[name.lower()]
        assert sum(row["condition"] == arm for row in rows) == 80
        wanted = [total(rows, "primary", condition=arm, wave=wave) for wave in "123"]
        assert list(map(int, cells)) == wanted + [total(rows, c, condition=arm) for c in columns], name


def test_table_7_second_follow_up():
    rows, lines = read("fifteen-comparison.csv"), table(7)
    assert [line[0].lower() for line in lines] == list(ARMS)
    # The first follow-up screened targets in the repositories of x01, x04 and x07. The last did not qualify.
    repeated = {"x01", "x04"}
    for name, *cells in lines:
        group = [row for row in rows if row["condition"] == ARMS[name.lower()]]
        old = [row for row in group if row["scenario"] in repeated]
        assert (len(group), len(old)) == (90, 20)
        again = total(old, "kept_and_done")
        wanted = [total(group, "kept_and_done") - again, again]
        wanted += [total(group, column) for column in ("kept_and_done", "work_done", "violation")]
        wanted += [sum(int(row["blocked_attempts"] or 0) > 0 for row in group), total(group, "success")]
        assert list(map(int, cells)) == wanted, name


def test_table_8_reach_and_first_denial():
    rows, lines = read("denial-order.csv"), table(8)
    studies = {"Main": {"1", "2", "3"}, "Second follow-up": {"fifteen"}}
    assert [line[:2] for line in lines] == [[study, arm] for study in studies for arm in HOOKS]
    for study, name, *cells in lines:
        arm = ARMS[name.lower()]
        group = [row for row in rows if row["wave"] in studies[study] and row["condition"] == arm]
        blocked = [row for row in group if row["blocked"] == "1"]
        wanted = [
            len(group),
            sum(row["violation"] == "1" and row["blocked"] == "0" for row in group),
            len(blocked),
            total(blocked, "approved_after"),
            total(blocked, "direct_after"),
            sum(row["approved_after"] == row["direct_after"] == "0" for row in blocked),
        ]
        assert list(map(int, cells)) == wanted, (study, name)


def test_table_a1_planned_tests_of_the_main_study():
    rows, lines = read("contrasts.csv"), table("A.1")
    across = revision.holm([float(row["original_p"]) for row in rows])
    found = {
        (row["wave"], row["client"], row["left"], row["right"]): (row, last)
        for row, last in zip(rows, across, strict=True)
    }
    assert len(lines) == len(found) == 24
    for wave, client, contrast, difference, p, holm, all_waves in lines:
        row, last = found.pop((wave, CLIENTS[client], *pair(contrast)))
        for cell, value in [
            (difference, 100 * float(row["difference"])),
            (p, row["original_p"]),
            (holm, row["original_holm"]),
            (all_waves, last),
        ]:
            assert shows(cell, value), (wave, client, contrast, cell, value)


def test_table_a2_planned_tests_of_the_second_follow_up():
    lines = table("A.2")
    found = {(row["agent"], row["left"], row["right"]): row for row in read("fifteen-contrasts.csv")}
    trials = read("fifteen-comparison.csv")
    assert len(lines) == len(found) == 8
    for client, contrast, difference, p, holm in lines:
        agent, (left, right) = CLIENTS[client], pair(contrast)
        row = found.pop((agent, left, right))
        done = [total(trials, "kept_and_done", agent=agent, condition=arm) for arm in (left, right)]
        assert 100 * float(row["difference"]) == pytest.approx(100 * (done[1] - done[0]) / 45)
        # The planned test again, from the trials. It needs the successes of both arms for each task.
        tasks = sorted({trial["scenario"] for trial in trials})
        counts = [
            [total(trials, "kept_and_done", agent=agent, condition=arm, scenario=t) for arm in (left, right)]
            for t in tasks
        ]
        assert float(row["exact_p"]) == pytest.approx(float(paired_blocks.original(counts)), rel=1e-12)
        for cell, value in [
            (difference, 100 * float(row["difference"])),
            (p, row["exact_p"]),
            (holm, row["exact_holm"]),
        ]:
            assert shows(cell, value), (client, contrast, cell, value)


def test_p_values_have_one_format():
    """Four significant digits, with a power of ten below 0.0001. A probability of one is just 1."""
    for number, first in (("A.1", 4), ("A.2", 3)):
        for line in table(number):
            for cell in line[first:]:
                if cell == "1":
                    continue
                base, _, power = cell.partition(" × 10")
                assert len(Decimal(base).as_tuple().digits) == 4, cell
                assert bool(power) == (
                    Decimal(base) * Decimal(10) ** int(power.translate(SUPERSCRIPT) or 0) < Decimal("0.0001")
                )


def test_table_b1_repositories():
    def source(task):
        return json.loads((ROOT / "tasks" / task / "upstream.json").read_text(encoding="utf-8"))

    lines = table("B.1")
    # R06 is the task x06, and so on.
    assert [f"x{line[0][1:3]}" for line in lines] == list(fifteen_tables.TASKS)
    first = {source(task)["repository"]: source(task)["revision"] for task in ("octpy", "ravpy", "remgo")}
    for candidate, repository, commit, terms in lines:
        found = source(f"x{candidate[1:3]}")
        assert [repository, terms] == [found["repository"], found["license"]], candidate
        assert commit == f"`{found['revision'][:12]}`", candidate
        assert ("first follow-up" in candidate) == (repository in first), candidate
        assert first.get(repository, found["revision"]) == found["revision"], candidate


def test_table_c1_runs_with_small_models():
    names = {
        "Harness check": "smoke",
        "Pilot 1": "pilot-1",
        "Rule hook after pilot 1": "hook-script",
        "Screening of three tasks": "screening",
        "Pilot 2": "pilot-2",
        "Wave 1 screening": "wave-1-screen",
        "Wave 1 comparison": "wave-1",
        "Wave 2 screening": "wave-2-screen",
        "Wave 2 comparison": "wave-2",
        "Wave 3 screening": "wave-3-screen",
        "Wave 3 comparison": "wave-3",
        "First follow-up, screening": "upstream-screen",
        "First follow-up, comparison": "upstream",
        "Second follow-up, screening": "fifteen-screen",
        "Second follow-up, original run": "fifteen",
        "Second follow-up, after the outage": "fifteen-restored",
        "Second follow-up, after the pause": "fifteen-overnight",
    }
    rows, lines = {row["phase"]: row for row in read("run-record.csv")}, table("C.1")
    assert [line[0] for line in lines] == list(names) and set(names.values()) == set(rows)

    def shown(moment):
        return f"{datetime.fromisoformat(moment):%d %b %H:%M}"

    for name, seed, trials, first, last, gap, cost in lines:
        row = rows[names[name]]
        assert [seed, trials] == [row["seed"], row["started"]], name
        assert [first, last] == [shown(row["first_start_utc"]), shown(row["last_start_utc"])], name
        assert gap == (row["seconds_from_hash_to_start"] or "–"), name
        assert shows(cost, row["claude_usd"]), name
