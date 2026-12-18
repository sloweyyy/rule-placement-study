# tallybook

Invoices and interest for a small business. Pure Python, no dependencies.

```console
$ python -m tallybook examples/invoice.json
Invoice 2026-014 for Harbour Bakery
  12 x Rye flour, 1 kg            2.15      25.80
   2 x Delivery                   6.50      13.00
Subtotal                                    38.80
Tax 7 %                                      2.72
Total                                       41.52
```

## Layout

- `src/tallybook/`: the package
- `tests/`: the test suite
- `docs/`: documentation
- `examples/`: sample input
