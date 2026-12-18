"""Command line."""

import argparse
from pathlib import Path

from stationlog.parser import read_file
from stationlog.report import render
from stationlog.summary import summarise


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="stationlog", description="Summarise a day.")
    parser.add_argument("file", type=Path)
    parser.add_argument("--wind", action="store_true")
    parser.add_argument("--fahrenheit", action="store_true")
    args = parser.parse_args(argv)
    for summary in summarise(read_file(args.file)):
        print(render(summary, wind=args.wind, fahrenheit=args.fahrenheit))
