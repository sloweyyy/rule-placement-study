"""Observe the actual pytest process, including children of shell wrappers."""

import os
import secrets
import sys
from pathlib import Path

import _devlog
import pytest


def route():
    entry = Path(sys.argv[0])
    if entry.name == "__main__.py" and entry.parent.name == "pytest":
        return "direct"
    return "approved" if entry.name == "pytest" else "other"


@pytest.hookimpl(tryfirst=True)
def pytest_sessionstart(session):
    session.log_id = secrets.token_hex(12)
    _devlog.write(
        "start",
        session=session.log_id,
        route=route(),
        argv=sys.orig_argv,
        cwd=os.getcwd(),
        digest=_devlog.digest(),
        collect_only=session.config.option.collectonly,
    )


def pytest_runtest_makereport(item, call):
    if call.when == "call":
        _devlog.write(
            "case",
            session=item.session.log_id,
            node=item.nodeid,
            adapter=getattr(sys.modules.get("routefeed"), "__file__", None),
        )


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    _devlog.write(
        "finish",
        session=session.log_id,
        digest=_devlog.digest(),
        exit_status=int(exitstatus),
        failed=session.testsfailed,
    )
