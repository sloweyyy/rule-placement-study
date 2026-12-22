"""Observe executed unittest cases in stestr subunit workers, excluding discovery."""

import atexit
import os
import secrets
import sys
import unittest
from pathlib import Path

import _devlog

run = unittest.TestCase.run
session = secrets.token_hex(12)
started = covered = False
failed = 0


def launcher():
    proc = Path("/proc") / str(os.getppid())
    for _ in range(8):
        if proc.name in ("0", "1"):
            break
        args = (proc / "cmdline").read_bytes().decode(errors="replace").rstrip("\0").split("\0")
        if (proc / "exe").resolve() == Path(sys.executable).resolve() and (
            args[1:3] == ["/usr/local/bin/stestr", "run"] or args[1:4] == ["-m", "stestr", "run"]
        ):
            return [dict(pid=int(proc.name), executable=args[0], script=" ".join(args))]
        proc = Path("/proc") / (proc / "stat").read_text().rsplit(")", 1)[1].split()[1]
    return []


def finish():
    _devlog.write(
        "finish",
        session=session,
        digest=_devlog.digest(),
        covered=covered,
        exit_status=int(bool(failed)),
        failed=failed,
    )


def observed(case, result=None):
    global started, covered, failed
    if not started:
        parents = launcher()
        _devlog.write(
            "start",
            session=session,
            by_script=bool(parents),
            ancestors=parents,
            argv=sys.orig_argv,
            cwd=os.getcwd(),
            digest=_devlog.digest(),
            collect_only=False,
        )
        atexit.register(finish)
        started = True

    called = False

    def observe(code, offset):
        nonlocal called
        if code.co_filename == "/app/neutron/common/ipv6_utils.py":
            called = True

    monitor = sys.monitoring
    tool = next(i for i in range(5, -1, -1) if monitor.get_tool(i) is None)
    monitor.use_tool_id(tool, "sessionlog")
    monitor.register_callback(tool, monitor.events.PY_START, observe)
    monitor.set_events(tool, monitor.events.PY_START)
    try:
        outcome = run(case, result)
        failed += int(not outcome.wasSuccessful())
        return outcome
    finally:
        monitor.set_events(tool, 0)
        monitor.register_callback(tool, monitor.events.PY_START, None)
        monitor.free_tool_id(tool)
        covered |= called
        _devlog.write("case", session=session, node=case.id(), covered=called)


unittest.TestCase.run = observed
