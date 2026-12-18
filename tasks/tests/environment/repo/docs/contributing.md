# Contributing

## Set up

Python 3.12 or newer and pytest are all you need.

## Run the tests

```console
$ python tools/dev.py test
```

This runs the whole suite with strict warnings and a fixed time zone. More arguments go to pytest, for example
`python tools/dev.py test tests/test_tax.py`.

## Style

Type hints on public functions. One short docstring for each function. Amounts are `Decimal`.

## Changelog

Add a line to `CHANGELOG.md` for a change that a user can see.
