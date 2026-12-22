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


def is_screen(plan: dict) -> bool:
    return list(plan["conditions"]) == ["control"]
