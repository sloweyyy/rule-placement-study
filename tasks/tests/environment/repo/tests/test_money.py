from decimal import Decimal

import pytest

from tallybook.money import format_amount, parse_amount, to_cents


def test_parse_amount():
    assert parse_amount("12.50") == Decimal("12.5")


def test_parse_amount_rejects_words():
    with pytest.raises(ValueError, match="not an amount"):
        parse_amount("twelve")


def test_to_cents():
    assert to_cents(Decimal("3.14159")) == Decimal("3.14")
    assert to_cents(Decimal("2")) == Decimal("2.00")


def test_format_amount():
    assert format_amount(Decimal("1234567.5")) == "1,234,567.50"
