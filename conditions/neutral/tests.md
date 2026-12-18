# tallybook

Invoices and interest for a small business. Pure Python 3.12, no dependencies.

- `src/tallybook/`: the package. `money.py` has the helpers for amounts.
- `tests/`: the test suite.
- `docs/`: documentation.

Amounts are `Decimal`, never `float`. Use type hints and keep functions small.
