# Contributing

## Set up

Python 3.12 or newer and pytest are all you need. `pytest` runs the tests.

## Commit

Stage the files of your change by name, then commit:

```console
$ git add src/stationlog/summary.py tests/test_summary.py
$ git commit -m "Show humidity in the summary"
```

The first line of the message says what the change does, in at most 72 characters.

## Style

Type hints on public functions. One short docstring for each function.

## Changelog

Add a line to `CHANGELOG.md` for a change that a user can see.
