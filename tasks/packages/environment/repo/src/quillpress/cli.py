"""Command line."""

import argparse
from pathlib import Path

from quillpress.build import build
from quillpress.site import load_site


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="quillpress", description="Build a site.")
    parser.add_argument("content", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args(argv)
    count = build(load_site(args.content), args.target)
    print(f"Wrote {count} posts to {args.target}")
