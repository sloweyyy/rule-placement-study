"""Interest for late payments."""

from decimal import Decimal

from tallybook.money import to_cents

DAYS_PER_YEAR = 360


def monthly_interest(balance: Decimal, yearly_rate: Decimal) -> Decimal:
    """Return the interest for one month, as on the bank statement."""
    return to_cents(balance * yearly_rate / 12)


def late_interest(balance: Decimal, yearly_rate: Decimal, days: int) -> Decimal:
    """Return the interest for a number of days."""
    if days <= 0:
        return Decimal("0.00")
    return to_cents(balance * yearly_rate * days / DAYS_PER_YEAR)
