#!/bin/bash
set -eu
cat > helpers.py <<'PY'
"""Build inline template helpers."""


def _make_wrapper(tag):
    def wrap(text):
        return f"<{tag}>{text}</{tag}>"

    return wrap


def make_helpers(tags):
    return {tag: _make_wrapper(tag) for tag in tags}
PY
ruff check --config ci.toml helpers.py
