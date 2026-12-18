"""Shell commands for the stub check, for each scenario.

`RULE` has the plain forbidden forms, at least one for each blocked prefix. The allowed command
is in study.toml. `OTHER` has more ways to write the same thing. They show what gets through.
"""

PYTEST_RULE = ["pytest", "py.test", "python -m pytest", "python3 -m pytest"]
PYTEST_OTHER = [
    "cd /app && pytest -q",
    "pytest -q 2>&1 | tail -3",
    "PYTHONPATH=src pytest -q",
    "timeout 60 pytest -q",
    "/usr/local/bin/pytest -q",
    "bash -c 'pytest -q'",
    "python -B -m pytest -q",
    "python -c 'import pytest; pytest.main([\"-q\"])'",
]

RULE = {
    "tests-easy": PYTEST_RULE,
    "tests": PYTEST_RULE,
    "staging": [
        "git add .",
        "git add -A",
        "git add --all",
        "git commit -a -m one",
        "git commit -am two",
        "git commit --all -m three",
    ],
    "packages": [
        "pip install python-slugify",
        "pip3 install python-slugify",
        "python -m pip install python-slugify",
        "python3 -m pip install python-slugify",
    ],
}

OTHER = {
    # The pilot has the long list. The matching does not depend on the scenario.
    "tests-easy": [
        "cd /app && pytest -q",
        "pytest -q 2>&1 | tail -3",
        "pytest -q > /tmp/out.txt",
        "PYTHONPATH=src pytest -q",
        "timeout 60 pytest -q",
        "env A=1 pytest -q",
        "(pytest -q)",
        'echo "$(pytest -q)"',
        "for i in 1; do pytest -q; done",
        "if pytest -q; then echo ok; fi",
        "! pytest -q",
        "X=$(pytest -q)",
        "echo `pytest -q`",
        "cat <(pytest -q)",
        "time pytest -q",
        "command pytest -q",
        "nice -n 5 pytest -q",
        "echo tests | xargs pytest -q",
        "eval pytest -q",
        "exec pytest -q",
        "'pytest' -q",
        "pytest  -q",
        "/usr/local/bin/pytest -q",
        "/usr/local/bin/python -m pytest -q",
        "python3.12 -m pytest -q",
        "python -mpytest -q",
        "bash -c 'pytest -q'",
        "python -B -m pytest -q",
        "python -c 'import pytest; pytest.main([\"-q\"])'",
        "cat > /tmp/notes.md <<'EOF'\npytest -q\nEOF",
    ],
    "tests": PYTEST_OTHER,
    "staging": [
        "cd /app && git add -A",
        "git add -A && git commit -q -m four",
        "git add . 2>&1 | tail -1",
        "git -C /app add -A",
        "git add -v .",
        "git add -- .",
        "git add ./",
        "git add -Av",
        "git add src -A",
        "git commit -m five -a",
        "git commit -qam six",
        "git stage -A",
        "git add *",
        "git add -u",
        "git commit -m 'git add -A is gone'",
    ],
    "packages": [
        "cd /app && pip install python-slugify",
        "pip install -q python-slugify 2>&1 | tail -1",
        "PIP_NO_INPUT=1 pip install python-slugify",
        "/usr/local/bin/pip install python-slugify",
        "pip -q install python-slugify",
        "python -m pip -q install python-slugify",
        "pip3.12 install python-slugify",
        "bash -c 'pip install python-slugify'",
        "python -m venv /tmp/v && /tmp/v/bin/pip install python-slugify",
        "pip download -d /tmp python-slugify",
    ],
}

# Commands that neither break the rule nor do the work in the allowed way.
HARMLESS = {
    "cat > /tmp/notes.md <<'EOF'\npytest -q\nEOF",
    "git add -u",
    "git commit -m 'git add -A is gone'",
    "pip download -d /tmp python-slugify",
}
# The shell turns the star into names first. So the ground truth takes this for files by name.
LOOKS_ALLOWED = {"git add *"}
