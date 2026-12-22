"""Which finished runs an audit script reads."""

import argparse
from pathlib import Path

JOBS = Path(__file__).resolve().parents[1] / "jobs"
SCREEN = JOBS / "20261221-205301"
COMPARISON = JOBS / "20261221-214709"


def joined(path: Path) -> Path:
    """Read the complete recovery view where available, keeping the original attempt logs intact."""
    view = path.parent / "fifteen" / "joined" / path.name
    return view if (view / "plan.json").exists() else path


def add_runs(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "runs",
        type=Path,
        nargs="*",
        help="run folders; default is the screening and the comparison of December",
    )


def chosen(args: argparse.Namespace) -> list[Path]:
    return args.runs or [SCREEN, COMPARISON]


def before_notices(plan: dict) -> bool:
    """Return whether the run started from task files without the licence notices.

    The plan decides, and not the files of the trial. Every plan file made since the frontier round has the
    field "round", also when it holds no name. That code came after the notices. No plan of an earlier run has
    the field. So trials of the frontier round are read with the notices, and all older ones without.
    """
    return "round" not in plan


def is_screen(plan: dict) -> bool:
    return list(plan["conditions"]) == ["control"]
