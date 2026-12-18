from decimal import Decimal

import pytest

from tallybook.discount import discount_amount
from tallybook.tax import tax_amount


def test_tax():
    assert tax_amount(Decimal("38.80"), Decimal("0.07")) == Decimal("2.72")


def test_negative_tax_is_an_error():
    with pytest.raises(ValueError, match="cannot be negative"):
        tax_amount(Decimal(1), Decimal("-0.1"))


def test_discount():
    assert discount_amount(Decimal("80"), Decimal("0.25")) == Decimal("20.00")


def test_discount_must_be_less_than_everything():
    with pytest.raises(ValueError, match="less than 1"):
        discount_amount(Decimal(1), Decimal(1))
