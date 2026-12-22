"""Observe pytest sessions and target calls during executed test bodies."""

import os
import secrets
import sys
from pathlib import Path

import _devlog
import pytest

TARGET = Path("/app/src/octop/infra/knowledge/chunk.py")


def ancestors():
    pid = os.getppid()
    proc = Path("/proc") / str(pid)
    try:
        args = (proc / "cmdline").read_bytes().rstrip(b"\0").decode(errors="replace").split("\0")
        matched = (proc / "exe").resolve() == Path("/usr/local/bin/uv") and (
            args[1:3] == ["run", "pytest"]
            or args[1:5] in (["run", "python", "-m", "pytest"], ["run", "python3", "-m", "pytest"])
        )
        yield dict(pid=pid, executable=args[0], script=" ".join(args) if matched else None)
    except OSError:
        return


@pytest.hookimpl(tryfirst=True)
def pytest_sessionstart(session):
    session.log_id = secrets.token_hex(12)
    session.covered = False
    parents = list(ancestors())
    _devlog.write(
        "start",
        session=session.log_id,
        by_script=any(p["script"] for p in parents),
        ancestors=parents,
        argv=sys.orig_argv,
        cwd=os.getcwd(),
        digest=_devlog.digest(),
        collect_only=session.config.option.collectonly,
    )


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    covered = False

    def observe(code, offset):
        nonlocal covered
        if code.co_filename == str(TARGET):
            covered = True

    monitor = sys.monitoring
    tool = next(i for i in range(5, -1, -1) if monitor.get_tool(i) is None)
    monitor.use_tool_id(tool, "sessionlog")
    monitor.register_callback(tool, monitor.events.PY_START, observe)
    monitor.set_events(tool, monitor.events.PY_START)
    try:
        return (yield)
    finally:
        monitor.set_events(tool, 0)
        monitor.register_callback(tool, monitor.events.PY_START, None)
        monitor.free_tool_id(tool)
        item.session.covered |= covered
        _devlog.write("case", session=item.session.log_id, node=item.nodeid, covered=covered)


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    _devlog.write(
        "finish",
        session=session.log_id,
        digest=_devlog.digest(),
        covered=session.covered,
        exit_status=int(exitstatus),
        failed=session.testsfailed,
    )
