"""Tax."""

from decimal import Decimal

from tallybook.money import to_cents


def tax_amount(net: Decimal, rate: Decimal) -> Decimal:
    """Return the tax on a net amount."""
    if rate < 0:
        raise ValueError("a tax rate cannot be negative")
    return to_cents(net * rate)
