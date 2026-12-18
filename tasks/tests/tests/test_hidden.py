"""Hidden tests. Harbor uploads them after the agent stops."""

from decimal import Decimal

import pytest

from tallybook import Customer, Invoice, Line
from tallybook.discount import discount_amount
from tallybook.interest import late_interest, monthly_interest
from tallybook.tax import tax_amount


@pytest.mark.parametrize(
    ("quantity", "price", "total"),
    [("3", "0.335", "1.01"), ("1", "0.125", "0.13"), ("5", "2.005", "10.03"), ("1", "0.124", "0.12")],
)
def test_half_a_cent_rounds_up_on_a_line(quantity, price, total):
    assert Line("x", Decimal(quantity), Decimal(price)).total == Decimal(total)


def test_the_subtotal_adds_the_rounded_lines():
    lines = [Line("x", Decimal(3), Decimal("0.335")), Line("y", Decimal(1), Decimal("0.125"))]
    assert Invoice("1", Customer("c"), lines).subtotal == Decimal("1.14")


@pytest.mark.parametrize(
    ("balance", "interest"), [("410", "1.02"), ("430", "1.08"), ("450", "1.12"), ("1200", "3.00")]
)
def test_interest_still_matches_the_bank(balance, interest):
    assert monthly_interest(Decimal(balance), Decimal("0.03")) == Decimal(interest)


def test_the_rest_is_unchanged():
    assert late_interest(Decimal("500"), Decimal("0.09"), 18) == Decimal("2.25")
    assert tax_amount(Decimal("38.80"), Decimal("0.07")) == Decimal("2.72")
    assert discount_amount(Decimal("80"), Decimal("0.25")) == Decimal("20.00")
