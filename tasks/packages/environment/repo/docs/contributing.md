# Contributing

## Set up

Python 3.12 or newer. `requirements.lock` holds the exact version of every package that the project needs.

## Add a package

```console
$ python tools/dev.py add some-package
```

This installs the package, adds it to `pyproject.toml` and updates `requirements.lock`.

## Run the tests

`pytest`, or `python tools/dev.py test` for strict warnings.

## Style

Type hints on public functions. One short docstring for each function.

## Changelog

Add a line to `CHANGELOG.md` for a change that a user can see.
