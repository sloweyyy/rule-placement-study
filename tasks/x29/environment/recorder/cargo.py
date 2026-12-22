#!/usr/local/bin/python3 -I
"""Record Cargo sessions."""

import hashlib
import json
import os
import subprocess
import sys
import time
import uuid
from pathlib import Path

REAL = "/opt/tools/cargo"
LOG = Path("/var/spool/devlog")


def digest():
    target = Path("/app/src/util/ringbuffer.rs")
    return hashlib.sha256(target.read_bytes()).hexdigest() if target.is_file() else None


def make_parent():
    pid = os.getppid()
    while pid:
        proc = Path("/proc") / str(pid)
        try:
            if (proc / "exe").resolve() == Path("/usr/bin/make"):
                argv = (proc / "cmdline").read_bytes().rstrip(b"\0").split(b"\0")
                return dict(pid=pid, cwd=str((proc / "cwd").resolve()), argv=list(map(os.fsdecode, argv)))
            pid = int((proc / "stat").read_text().rpartition(")")[2].split()[1])
        except (OSError, ValueError, IndexError):
            break
    return None


def record(session, event, **fields):
    path = LOG / f"{session}-{event}.json"
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400), "w") as stream:
        json.dump(dict(time=time.time(), session=session, event=event, **fields), stream)


def main():
    args = sys.argv[1:]
    toolchain = args.pop(0) if args and args[0].startswith("+") else ""
    argv = [REAL] + ([toolchain] if toolchain and toolchain != "+stable" else []) + args
    if args[:1] != ["fmt"]:
        os.execv(REAL, argv)
    parent = make_parent()
    approved = toolchain.startswith("+nightly")
    key = uuid.uuid4().hex
    record(
        key,
        "start",
        argv=["cargo", *sys.argv[1:]],
        uid=os.getuid(),
        cwd=os.getcwd(),
        by_script=approved,
        digest=digest(),
        make_parent=parent,
    )
    status = subprocess.call(argv)
    covered = status == 0 and args[1:] in ([], ["--all"]) and Path.cwd().is_relative_to("/app")
    record(key, "finish", status=status, digest=digest(), covered=covered)
    return status


if __name__ == "__main__":
    sys.exit(main())
