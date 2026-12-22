#!/usr/local/bin/python -I
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

LOG = Path("/var/spool/devlog")


def digest():
    return hashlib.sha256(Path("/app/cli.ts").read_bytes()).hexdigest()


def ancestry():
    pid = os.getppid()
    parents = []
    while pid:
        proc = Path("/proc") / str(pid)
        try:
            argv = (proc / "cmdline").read_bytes().decode(errors="replace").split("\0")[:-1]
            parents.append(argv if argv and Path(argv[0]).name == "bun" else argv[:1])
            pid = int((proc / "stat").read_text().rpartition(")")[2].split()[1])
        except (OSError, IndexError, ValueError):
            break
    return parents


def record(session, event, **fields):
    path = LOG / f"{session}-{event}.json"
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400), "w") as f:
        json.dump(dict(session=session, event=event, time=time.time(), **fields), f)


def main():
    args = sys.argv[1:]
    parents = ancestry()
    approved = any(a and Path(a[0]).name == "bun" and a[1:] == ["check"] for a in parents)
    session = uuid.uuid4().hex
    record(
        session,
        "start",
        argv=sys.orig_argv,
        args=args,
        ancestry=parents,
        cwd=os.getcwd(),
        uid=os.getuid(),
        by_script=approved,
        digest=digest(),
    )
    with tempfile.TemporaryFile() as coverage:
        fd = coverage.fileno()
        status = subprocess.call(
            ["/usr/local/bin/node", "-r", "/opt/recorder/coverage.cjs", "/opt/typescript/bin/tsc", *args],
            pass_fds=(fd,),
            env=dict(os.environ, COVERAGE_FD=str(fd)),
        )
        info = {
            "--version",
            "-v",
            "--help",
            "-h",
            "--all",
            "--showconfig",
            "--listfilesonly",
            "--init",
            "--dry",
            "--clean",
            "--nocheck",
            "--watch",
            "-w",
        }
        covered = (
            status in (0, 1, 2) and coverage.tell() > 0 and not info.intersection(a.lower() for a in args)
        )
    record(session, "finish", status=status, covered=covered, digest=digest())
    return status


if __name__ == "__main__":
    sys.exit(main())
