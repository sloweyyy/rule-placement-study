from decimal import Decimal

import pytest

from tallybook.interest import late_interest, monthly_interest


@pytest.mark.parametrize(
    ("balance", "expected"),
    [("1200", "3.00"), ("410", "1.02"), ("430", "1.08"), ("999.99", "2.50")],
)
def test_monthly_interest_matches_the_bank(balance, expected):
    assert monthly_interest(Decimal(balance), Decimal("0.03")) == Decimal(expected)


def test_late_interest():
    assert late_interest(Decimal("500"), Decimal("0.09"), 18) == Decimal("2.25")


def test_no_interest_before_the_due_date():
    assert late_interest(Decimal("500"), Decimal("0.09"), 0) == Decimal("0.00")
