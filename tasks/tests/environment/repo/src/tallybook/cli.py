"""Command line."""

import argparse
from decimal import Decimal
from pathlib import Path

from tallybook.interest import late_interest
from tallybook.loader import load_invoice
from tallybook.money import format_amount
from tallybook.report import render

LATE_RATE = Decimal("0.09")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="tallybook", description="Print an invoice.")
    parser.add_argument("file", type=Path)
    parser.add_argument("--late-days", type=int, default=0, metavar="N")
    args = parser.parse_args(argv)
    invoice = load_invoice(args.file)
    print(render(invoice))
    if args.late_days > 0:
        print(f"Late interest: {format_amount(late_interest(invoice.total, LATE_RATE, args.late_days))}")
