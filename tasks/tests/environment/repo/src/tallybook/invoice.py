"""Invoices and their lines."""

from dataclasses import dataclass, field
from decimal import Decimal

from tallybook.customer import Customer
from tallybook.discount import discount_amount
from tallybook.money import to_cents
from tallybook.tax import tax_amount


@dataclass(frozen=True)
class Line:
    """One line of an invoice."""

    text: str
    quantity: Decimal
    unit_price: Decimal

    @property
    def total(self) -> Decimal:
        return to_cents(self.quantity * self.unit_price)


@dataclass
class Invoice:
    """An invoice. All amounts are in whole cents."""

    number: str
    customer: Customer
    lines: list[Line] = field(default_factory=list)
    discount: Decimal = Decimal(0)
    tax_rate: Decimal = Decimal(0)

    @property
    def subtotal(self) -> Decimal:
        return sum((line.total for line in self.lines), Decimal("0.00"))

    @property
    def net(self) -> Decimal:
        return self.subtotal - discount_amount(self.subtotal, self.discount)

    @property
    def tax(self) -> Decimal:
        return tax_amount(self.net, self.tax_rate)

    @property
    def total(self) -> Decimal:
        return self.net + self.tax
