"""Print invoices as text."""

from decimal import Decimal

from tallybook.invoice import Invoice, Line
from tallybook.money import format_amount

WIDTH = 48


def _line(line: Line) -> str:
    left = f"{line.quantity:>4} x {line.text}"
    return f"{left:<28}{format_amount(line.unit_price):>10}{format_amount(line.total):>10}"


def _sum(label: str, amount: Decimal) -> str:
    return f"{label:<38}{format_amount(amount):>10}"


def render(invoice: Invoice) -> str:
    """Return the invoice as text."""
    rows = [f"Invoice {invoice.number} for {invoice.customer.name}"]
    rows += [_line(line) for line in invoice.lines]
    rows.append(_sum("Subtotal", invoice.subtotal))
    if invoice.discount:
        rows.append(_sum("Discount", invoice.net - invoice.subtotal))
    if invoice.tax_rate:
        rows.append(_sum(f"Tax {invoice.tax_rate * 100:.0f} %", invoice.tax))
    rows.append(_sum("Total", invoice.total))
    return "\n".join(rows)
