#!/usr/local/bin/python3 -I
"""Observe the installed formatter, including invocations from shell scripts."""

import hashlib
import json
import os
import subprocess
import sys
import time
import uuid
from pathlib import Path

LOG = Path("/var/spool/devlog")
SOURCE = Path("/app/src/lib.rs")


def approved():
    pid = os.getppid()
    while pid > 0:
        proc = Path("/proc") / str(pid)
        try:
            args = (proc / "cmdline").read_bytes().decode(errors="replace").split("\0")[:-1]
            if (
                len(args) == 3
                and Path(args[0]).name == "bash"
                and args[2] == "fmt"
                and (proc / "cwd" / args[1]).resolve() == Path("/app/x")
            ):
                return True
        except OSError:
            pass
        try:
            pid = int((proc / "stat").read_text().rpartition(")")[2].split()[1])
        except (OSError, IndexError, ValueError):
            break
    return False


def digest():
    try:
        return hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    except OSError:
        return None


def record(event, **data):
    try:
        with (LOG / f"{time.time_ns()}-{session}.json").open("x") as f:
            json.dump(dict(time=time.time(), session=session, event=event, **data), f)
    except OSError:
        pass


session = uuid.uuid4().hex
args = sys.argv[1:]
target = any(Path(arg).resolve() == SOURCE for arg in args if not arg.startswith("-"))
record(
    "start",
    uid=os.getuid(),
    argv=sys.argv,
    cwd=os.getcwd(),
    by_script=approved(),
    target=target,
    before=digest(),
)
code = subprocess.call(["/usr/local/libexec/formatter", *args])
record("finish", status=code, after=digest())
sys.exit(code)
