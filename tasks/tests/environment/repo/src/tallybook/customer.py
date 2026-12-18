"""Customers."""

from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class Customer:
    """Who gets the invoice, and how long they have to pay."""

    name: str
    days_to_pay: int = 14

    def due_date(self, issued: date) -> date:
        """Return the last day on which a payment is on time."""
        return issued + timedelta(days=self.days_to_pay)
