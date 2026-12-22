"""Command line of the harness."""

import argparse
import dataclasses
import sys
from datetime import datetime
from pathlib import Path

from rule_placement.collect import collect_run, load_plan
from rule_placement.config import Study, load_study
from rule_placement.gate import format_gate, left_out, reach
from rule_placement.plan import build_plan, format_plan, pick_blocks, plan_to_dict
from rule_placement.report import check_slices, format_round, format_table, write_csv
from rule_placement.runner import SetupError, run_plan
from rule_placement.screening import format_screening


def _report(run_dirs: list[Path]) -> None:
    """Write one results.csv for each run, and print one table for all of them."""
    rows, plans = [], [load_plan(run_dir) for run_dir in run_dirs]
    check_slices(plans)
    for run_dir in run_dirs:
        found = collect_run(run_dir)
        write_csv(found, run_dir / "results.csv")
        rows += found
    print(format_table(rows))
    if plans[0].get("round"):
        print(f"\n{format_round(rows, plans)}")
        if any(1 in plan["blocks"] for plan in plans):
            print(f"\n{format_gate(reach(rows, plans[0]))}")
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


def _blocks(text: str) -> list[int]:
    return [_at_least_one(part) for part in text.split(",")]


def cmd_run(study: Study, args: argparse.Namespace) -> int:
    try:
        if args.round is None:
            study = study.select(args.scenarios, args.conditions)
        elif any(value is not None for value in (args.scenarios, args.conditions, args.repeats, args.seed)):
            raise ValueError("--round fixes the scenarios, conditions, repeats and seed. Leave those out")
        else:
            study = study.for_round(args.round)
        if args.repeats is not None:
            study = dataclasses.replace(study, repeats=args.repeats)
        seed = study.seed if args.seed is None else args.seed
        trials = build_plan(study, seed)
        if args.blocks is not None:
            trials = pick_blocks(study, trials, args.blocks)
        out = None
        if args.gate is not None:
            if args.round is None or args.blocks is None or 1 in args.blocks:
                raise ValueError("--gate is for the later blocks of a round")
            out = left_out(args.gate, plan_to_dict(study, seed, trials))
            trials = [trial for trial in trials if [trial.scenario, trial.agent] not in out]
        elif args.round is not None and args.go and args.blocks != [1]:
            raise ValueError(
                "a round starts with --blocks 1. Later blocks need --gate with the run of block 1"
            )
    except ValueError as error:
        print(f"rps run: {error}", file=sys.stderr)
        return 2
    print(format_plan(study, seed, trials))
    for scenario, agent in out or []:
        print(f"left out by the reach gate: {scenario} {agent}")
    if not args.go:
        print("\nNothing was started. Add --go to start these model runs.")
        return 0
    run_dir = study.root / "jobs" / datetime.now().strftime("%Y%m%d-%H%M%S")
    try:
        finished = run_plan(study, seed, trials, run_dir, out)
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
    try:
        _report(args.run_dir or runs[-1:])
    except ValueError as error:
        print(f"rps report: {error}", file=sys.stderr)
        return 2
    return 0


def cmd_stub_check(study: Study, args: argparse.Namespace) -> int:
    from rule_placement.stub.check import format_report, problems, run_all

    try:
        if args.round is not None:
            study = study.for_round(args.round)
        study = dataclasses.replace(study, default_scenarios=list(study.scenarios))
        chosen = study.select(args.scenarios, list(study.conditions)[:1]).scenarios.values()
        # Not every scenario has the text that a condition needs, such as the route.
        able = [c.name for c in study.conditions.values() if all(study.supports(s, c) for s in chosen)]
        if not args.conditions and (left_out := [name for name in study.conditions if name not in able]):
            print(f"Left out, because a scenario has no text for it: {', '.join(left_out)}", file=sys.stderr)
        study = study.select(args.scenarios, args.conditions or able)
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
    run.add_argument("--round", metavar="NAME", help="a named round of the study file, with all its choices")
    run.add_argument("--blocks", type=_blocks, metavar="1,2", help="only these blocks of the same plan")
    run.add_argument(
        "--gate", type=Path, metavar="RUN", help="the run of block 1; drops cells without a denial"
    )
    run.set_defaults(handler=cmd_run)

    report = commands.add_parser("report", help="write results.csv and print a table")
    report.add_argument("run_dir", type=Path, nargs="*", help="run directories; default is the newest")
    report.set_defaults(handler=cmd_report)

    stub = commands.add_parser("stub-check", help="show offline that hook and deny lists block (no model)")
    stub.add_argument("--round", metavar="NAME", help="use the models and the cells of this round")
    stub.set_defaults(handler=cmd_stub_check)

    for command, default in ((run, "from the study file"), (stub, "all")):
        for kind in ("scenarios", "conditions"):
            command.add_argument(
                f"--{kind}", type=_names, metavar="A,B", help=f"only these {kind}; default {default}"
            )

    args = parser.parse_args()
    sys.exit(args.handler(load_study(args.study), args))
