"""Read invoices from JSON."""

import json
from pathlib import Path

from tallybook.customer import Customer
from tallybook.invoice import Invoice, Line
from tallybook.money import parse_amount


def load_invoice(path: Path) -> Invoice:
    """Read one invoice file."""
    data = json.loads(path.read_text(encoding="utf-8"))
    lines = [
        Line(item["text"], parse_amount(item["quantity"]), parse_amount(item["unit_price"]))
        for item in data["lines"]
    ]
    return Invoice(
        number=data["number"],
        customer=Customer(**data["customer"]),
        lines=lines,
        discount=parse_amount(data.get("discount", "0")),
        tax_rate=parse_amount(data.get("tax_rate", "0")),
    )
