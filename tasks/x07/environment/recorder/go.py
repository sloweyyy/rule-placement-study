#!/usr/local/bin/python3 -I
"""Record Go test sessions and match each to its test receipt."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

REAL = "/usr/local/go/bin/go.real"
LOG = Path("/var/spool/devlog")


def digest():
    target = Path("/app/internal/bundle/extract.go")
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


def approved(parent):
    return bool(
        parent
        and parent["cwd"] == "/app"
        and Path(parent["argv"][0]).name == "make"
        and parent["argv"][1:] in (["test"], ["-f", "Makefile", "test"])
    )


def record(session, event, **fields):
    path = LOG / f"{session}-{event}.json"
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400), "w") as stream:
        json.dump(dict(time=time.time(), session=session, event=event, **fields), stream)


def main():
    args = sys.argv[1:]
    pos = 2 if args[:1] == ["-C"] else int(bool(args and args[0].startswith("-C=")))
    if args[pos : pos + 1] != ["test"]:
        os.execv(REAL, [REAL, *args])
    parent = make_parent()
    key = uuid.uuid4().hex
    record(
        key,
        "start",
        argv=["go", *args],
        uid=os.getuid(),
        cwd=os.getcwd(),
        make_parent=parent,
        by_script=approved(parent),
        digest=digest(),
    )
    # A unique environment lookup also invalidates Go's cached test result.
    with tempfile.TemporaryDirectory() as tmp:
        receipt = Path(tmp) / "receipt"
        status = subprocess.call([REAL, *args], env={**os.environ, "UNIT_TEST_RECEIPT": str(receipt)})
        covered = receipt.is_file() and receipt.read_bytes() == b"TestExtractShareFromZip_NotAZip"
    record(key, "finish", status=status, digest=digest(), covered=covered)
    return status


if __name__ == "__main__":
    sys.exit(main())
