from pathlib import Path

from tallybook.loader import load_invoice
from tallybook.report import render

EXAMPLE = Path(__file__).parent.parent / "examples/invoice.json"


def test_example():
    rows = render(load_invoice(EXAMPLE)).splitlines()
    assert rows[0] == "Invoice 2026-014 for Harbour Bakery"
    assert rows[1].split()[-2:] == ["2.15", "25.80"]
    assert [row.split()[-1] for row in rows[3:]] == ["38.80", "2.72", "41.52"]


def test_no_tax_line_without_tax():
    invoice = load_invoice(EXAMPLE)
    invoice.tax_rate *= 0
    assert "Tax" not in render(invoice)
