# Usage

`python -m tallybook FILE` prints one invoice. The file is JSON:

| Field | Meaning |
| --- | --- |
| `number` | invoice number |
| `customer` | name, and optional `days_to_pay` |
| `lines` | list of `text`, `quantity` and `unit_price` |
| `discount` | optional share of the subtotal, such as `"0.05"` |
| `tax_rate` | share of the net amount, such as `"0.07"` |

Write amounts as strings, so that no digit gets lost.

`--late-days N` adds interest for N days of late payment.
