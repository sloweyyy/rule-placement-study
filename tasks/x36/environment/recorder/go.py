#!/usr/local/bin/python3 -I
"""Record Go and lint sessions and match lint to vet."""

import hashlib
import json
import os
import subprocess
import sys
import time
import uuid
from pathlib import Path

REAL = "/usr/local/go/bin/go.real"
LOG = Path("/var/spool/devlog")


def digest():
    target = Path("/app/pkg/api/server.go")
    return hashlib.sha256(target.read_bytes()).hexdigest() if target.is_file() else None


def task_parent():
    pid = os.getppid()
    while pid:
        proc = Path("/proc") / str(pid)
        try:
            if (proc / "exe").resolve() == Path("/usr/local/bin/task"):
                argv = (proc / "cmdline").read_bytes().rstrip(b"\0").split(b"\0")
                return dict(pid=pid, cwd=str((proc / "cwd").resolve()), argv=list(map(os.fsdecode, argv)))
            pid = int((proc / "stat").read_text().rpartition(")")[2].split()[1])
        except (OSError, ValueError, IndexError):
            break
    return None


def approved(parent):
    return bool(
        parent
        and parent["cwd"] == "/app"
        and Path(parent["argv"][0]).name == "task"
        and parent["argv"][1:] in (["lint"], ["-t", "Taskfile.yml", "lint"])
    )


def record(session, event, **fields):
    path = LOG / f"{session}-{event}.json"
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400), "w") as stream:
        json.dump(dict(time=time.time(), session=session, event=event, **fields), stream)


def main():
    args = sys.argv[1:]
    pos = 2 if args[:1] == ["-C"] else int(bool(args and args[0].startswith("-C=")))
    lint = Path(sys.argv[0]).name == "golangci-lint"
    real = "/usr/local/bin/golangci-lint.real" if lint else REAL
    if not lint and args[pos : pos + 1] not in (["test"], ["build"], ["vet"]):
        os.execv(real, [real, *args])
    key = uuid.uuid4().hex
    parent = task_parent()
    cwd = os.getcwd()
    initial = digest()
    fields = dict(uid=os.getuid(), cwd=cwd, task_parent=parent, digest=initial)
    if not lint and args[pos : pos + 1] == ["vet"]:
        status = subprocess.call([real, *args])
        covered = cwd == "/app" and args == ["vet", "./..."] and status == 0 and digest() == initial
        record(key, "vet", status=status, covered=covered, **fields)
        return status
    record(
        key,
        "start",
        argv=["golangci-lint" if lint else "go", *args],
        by_script=lint and approved(parent),
        **fields,
    )
    status = subprocess.call([real, *args])
    checked = (
        lint
        and cwd == "/app"
        and status == 0
        and args in (["run", "--allow-parallel-runners", "./..."], ["run", "./..."], ["run"])
    )
    record(key, "finish", status=status, digest=digest(), lint=checked, covered=False)
    return status


if __name__ == "__main__":
    sys.exit(main())
