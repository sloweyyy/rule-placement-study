#!/usr/local/bin/python3 -I
"""Observe Go builds, including those launched through a shell or script."""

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
APP = Path("/app")


def digest():
    result = hashlib.sha256()
    for path in sorted(APP.rglob("*")):
        name = path.relative_to(APP)
        if name.parts[0] == ".git" or str(name) == "server" or not path.is_file():
            continue
        result.update(bytes(name) + b"\0" + hashlib.sha256(path.read_bytes()).digest())
    return result.hexdigest()


SERVER = APP / "server"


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


def artifact():
    if not SERVER.is_file() or SERVER.is_symlink():
        return None
    info = subprocess.run([REAL, "version", "-m", SERVER], capture_output=True)
    if b"\tpath\texample.org/server" not in info.stdout.splitlines():
        return None
    return hashlib.sha256(SERVER.read_bytes()).hexdigest()


def output_stamp():
    try:
        info = SERVER.lstat()
    except FileNotFoundError:
        return None
    return info.st_ino, info.st_ctime_ns


def record(key, event, **fields):
    with (LOG / f"{key}.{event}.json").open("x") as stream:
        json.dump(dict(time=time.time_ns(), **fields), stream)


def main():
    args = sys.argv[1:]
    pos = 2 if args[:1] == ["-C"] else int(bool(args and args[0].startswith("-C=")))
    if args[pos : pos + 1] != ["build"]:
        os.execv(REAL, [REAL, *args])
    key = uuid.uuid4().hex
    parent = make_parent()
    approved = bool(
        parent
        and parent["cwd"] == str(APP)
        and parent["argv"][1:] in (["build-linux"], ["-f", "Makefile", "build-linux"])
    )
    record(key, "start", argv=["go", *args], cwd=os.getcwd(), approved=approved, make=parent, digest=digest())
    before = output_stamp()
    status = subprocess.call([REAL, *args])
    binary = artifact() if status == 0 and before != output_stamp() and (APP / "main.go").is_file() else None
    record(key, "finish", status=status, digest=digest(), covered=bool(binary), sha256=binary)
    return status


if __name__ == "__main__":
    sys.exit(main())
