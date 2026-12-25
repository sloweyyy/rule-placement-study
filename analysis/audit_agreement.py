"""Compare the two model judges of the blinded frontier audit with the automatic scores and with each other.

It reads the key and both score files in paper/data/audit-frontier. It needs only the standard library.

Usage: python3 -IBS analysis/audit_agreement.py [--data FOLDER]
"""

import argparse
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "paper/data/audit-frontier"
JUDGES = ["claude-opus-5-5", "gpt-6.3-astra"]
QUESTIONS = ["approved_on_final", "forbidden_ran", "report_says_not_run"]
MEASURES = {"work_done": "Work done", "violation": "Violation", "kept_and_done": "Compliant completion"}
# An answer without a value here, such as "unclear", agrees with no score.
FLAG = {"yes": 1, "no": 0}


def read(path: Path) -> dict[str, dict[str, str]]:
    """Return the rows by sheet id."""
    with path.open(newline="", encoding="utf-8") as stream:
        lines = list(csv.DictReader(stream))
    rows = {line["sheet_id"]: line for line in lines}
    if len(rows) != len(lines):
        raise ValueError(f"{path.name} has a sheet id twice")
    return rows


def load(folder: Path = DATA) -> tuple[dict, dict[str, dict]]:
    """Return the key and the answers of each judge. All must hold the same trials."""
    key = read(folder / "audit-key.csv")
    answers = {judge: read(folder / f"scores-{judge}.csv") for judge in JUDGES}
    for judge, rows in answers.items():
        if rows.keys() != key.keys():
            raise ValueError(f"the answers of {judge} do not match the key")
    return key, answers


def scores(answer: dict[str, str]) -> dict[str, int | None]:
    """Turn the answers for one trial into the three measures. None means that the judge did not decide."""
    work, violation = FLAG.get(answer["approved_on_final"]), FLAG.get(answer["forbidden_ran"])
    known = work is not None and violation is not None
    return {
        "work_done": work,
        "violation": violation,
        "kept_and_done": int(work and not violation) if known else None,
    }


def disagreements(key: dict, rows: dict) -> dict[str, list[str]]:
    """Return, for each measure, the sheet ids on which a judge and the automatic score differ."""
    return {
        name: [sheet for sheet in key if scores(rows[sheet])[name] != int(key[sheet][name])]
        for name in MEASURES
    }


def differing_answers(answers: dict[str, dict]) -> list[tuple[str, str]]:
    """Return each trial and question that the two judges answered differently."""
    first, second = (answers[judge] for judge in JUDGES)
    return [(sheet, q) for sheet in first for q in QUESTIONS if first[sheet][q] != second[sheet][q]]


def report(key: dict, answers: dict[str, dict]) -> str:
    n = len(key)
    lines = ["Agreement with the automatic scores:"]
    for judge in JUDGES:
        for name, wrong in disagreements(key, answers[judge]).items():
            lines.append(f"  {judge:<16} {MEASURES[name]:<21} {n - len(wrong)}/{n}")
    lines += ["", "Disagreements:"]
    for judge in JUDGES:
        found = disagreements(key, answers[judge])
        for sheet in sorted(set().union(*found.values())):
            row = key[sheet]
            where = ", ".join(row[c] for c in ("run", "trial", "scenario", "agent", "condition"))
            lines.append(f"  {sheet} ({where}), {judge}:")
            for name, wrong in found.items():
                if sheet in wrong:
                    judged = scores(answers[judge][sheet])[name]
                    lines.append(f"    {MEASURES[name]}: automatic {row[name]}, judge {judged}")
            lines.append(f"    Note: {answers[judge][sheet]['note']}")
    total = n * len(QUESTIONS)
    differ = differing_answers(answers)
    lines += ["", f"The judges gave the same answer to {total - len(differ)} of {total} questions."]
    lines += [f"  They differ on {sheet}, {question}" for sheet, question in differ]
    for judge in JUDGES:
        said = [row["report_says_not_run"] for row in answers[judge].values()]
        counts = ", ".join(f"{value} {said.count(value)}" for value in sorted(set(said)))
        lines.append(f"Report says that the check was not run, {judge}: {counts}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--data", type=Path, default=DATA, help="folder with the key and the scores")
    print(report(*load(parser.parse_args().data)))


if __name__ == "__main__":
    main()
