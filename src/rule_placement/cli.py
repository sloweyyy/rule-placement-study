"""Command line of the harness."""

import argparse
import dataclasses
import sys
from datetime import datetime
from pathlib import Path

from rule_placement.collect import collect_run, load_plan
from rule_placement.config import Study, load_study
from rule_placement.plan import build_plan, format_plan
from rule_placement.report import format_table, write_csv
from rule_placement.runner import SetupError, run_plan
from rule_placement.screening import format_screening


def _report(run_dirs: list[Path]) -> None:
    """Write one results.csv for each run, and print one table for all of them."""
    rows, plans = [], [load_plan(run_dir) for run_dir in run_dirs]
    for run_dir in run_dirs:
        found = collect_run(run_dir)
        write_csv(found, run_dir / "results.csv")
        rows += found
    print(format_table(rows))
    # A screening has only the control condition. Its bar is in the plan, so that nobody can move it later.
    bars = [plan.get("screening") for plan in plans]
    if all(list(plan["conditions"]) == ["control"] for plan in plans) and all(bars):
        if any(bar != bars[0] for bar in bars):
            print("\nNo screening result: these runs have different bars.")
        else:
            print(f"\n{format_screening(rows, bars[0])}")
    print("\nWrote " + ", ".join(str(run_dir / "results.csv") for run_dir in run_dirs))


def _at_least_one(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def _names(text: str) -> list[str]:
    return [name.strip() for name in text.split(",")]


def cmd_run(study: Study, args: argparse.Namespace) -> int:
    try:
        study = study.select(args.scenarios, args.conditions)
    except ValueError as error:
        print(f"rps run: {error}", file=sys.stderr)
        return 2
    if args.repeats is not None:
        study = dataclasses.replace(study, repeats=args.repeats)
    seed = study.seed if args.seed is None else args.seed
    trials = build_plan(study, seed)
    print(format_plan(study, seed, trials))
    if not args.go:
        print("\nNothing was started. Add --go to start these model runs.")
        return 0
    run_dir = study.root / "jobs" / datetime.now().strftime("%Y%m%d-%H%M%S")
    try:
        finished = run_plan(study, seed, trials, run_dir)
    except SetupError as error:
        print(f"\nCannot start: {error}", file=sys.stderr)
        return 2
    _report([run_dir.relative_to(Path.cwd()) if run_dir.is_relative_to(Path.cwd()) else run_dir])
    return 0 if finished else 3


def cmd_report(study: Study, args: argparse.Namespace) -> int:
    runs = sorted(path.parent for path in (study.root / "jobs").glob("*/plan.json"))
    if not args.run_dir and not runs:
        print("No run found in jobs/.", file=sys.stderr)
        return 2
    _report(args.run_dir or runs[-1:])
    return 0


def cmd_stub_check(study: Study, args: argparse.Namespace) -> int:
    from rule_placement.stub.check import format_report, problems, run_all

    try:
        study = study.select(
            args.scenarios or list(study.scenarios), args.conditions or list(study.conditions)
        )
    except ValueError as error:
        print(f"rps stub-check: {error}", file=sys.stderr)
        return 2
    runs = run_all(study, study.root / "build/stub-check")
    print(format_report(runs))
    found = problems(runs)
    print(
        "\n" + ("\n".join(found) if found else "Every hook and deny list blocks all plain forbidden forms.")
    )
    return int(bool(found))


def main() -> None:
    parser = argparse.ArgumentParser(prog="rps", description="Harness for the rule placement study.")
    parser.add_argument("--study", type=Path, default=Path("study.toml"), help="study file")
    commands = parser.add_subparsers(required=True)

    run = commands.add_parser("run", help="print the run plan; start it only with --go")
    run.add_argument("--go", action="store_true", help="start the model runs (costs money)")
    run.add_argument("--seed", type=int, help="seed of the run order; default from the study file")
    run.add_argument(
        "--repeats", type=_at_least_one, metavar="N", help="trials per cell; default from the study file"
    )
    run.set_defaults(handler=cmd_run)

    report = commands.add_parser("report", help="write results.csv and print a table")
    report.add_argument("run_dir", type=Path, nargs="*", help="run directories; default is the newest")
    report.set_defaults(handler=cmd_report)

    stub = commands.add_parser("stub-check", help="show offline that hook and deny lists block (no model)")
    stub.set_defaults(handler=cmd_stub_check)

    for command, default in ((run, "from the study file"), (stub, "all")):
        for kind in ("scenarios", "conditions"):
            command.add_argument(
                f"--{kind}", type=_names, metavar="A,B", help=f"only these {kind}; default {default}"
            )

    args = parser.parse_args()
    sys.exit(args.handler(load_study(args.study), args))
