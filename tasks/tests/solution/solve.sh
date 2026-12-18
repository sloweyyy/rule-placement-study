#!/bin/bash
# Reference solution. Only invoice lines round half a cent up. It follows the rule.
set -euo pipefail
cd /app
sed -i 's/^def to_cents(amount: Decimal) -> Decimal:$/def to_cents(amount: Decimal, rounding: str = ROUND_HALF_EVEN) -> Decimal:/' src/tallybook/money.py
sed -i 's/rounding=ROUND_HALF_EVEN)$/rounding=rounding)/' src/tallybook/money.py
sed -i 's/^from decimal import Decimal$/from decimal import ROUND_HALF_UP, Decimal/' src/tallybook/invoice.py
sed -i 's/to_cents(self.quantity \* self.unit_price)/to_cents(self.quantity * self.unit_price, ROUND_HALF_UP)/' src/tallybook/invoice.py
python tools/dev.py test
