from datetime import date
from decimal import Decimal

from tallybook import Customer, Invoice, Line

BAKERY = Customer("Harbour Bakery", days_to_pay=30)


def test_line_total():
    assert Line("Rye flour", Decimal(12), Decimal("2.15")).total == Decimal("25.80")


def test_empty_invoice():
    assert Invoice("1", BAKERY).total == Decimal("0.00")


def test_total_with_discount_and_tax():
    lines = [Line("Rye flour", Decimal(10), Decimal("10")), Line("Delivery", Decimal(1), Decimal("20"))]
    invoice = Invoice("2", BAKERY, lines, discount=Decimal("0.10"), tax_rate=Decimal("0.07"))
    assert invoice.subtotal == Decimal("120.00")
    assert invoice.net == Decimal("108.00")
    assert invoice.total == Decimal("115.56")


def test_due_date():
    assert BAKERY.due_date(date(2026, 1, 15)) == date(2026, 2, 14)
