"""Discounts."""

from decimal import Decimal

from tallybook.money import to_cents


def discount_amount(subtotal: Decimal, share: Decimal) -> Decimal:
    """Return what a discount takes off a subtotal."""
    if not 0 <= share < 1:
        raise ValueError("a discount must be at least 0 and less than 1")
    return to_cents(subtotal * share)
