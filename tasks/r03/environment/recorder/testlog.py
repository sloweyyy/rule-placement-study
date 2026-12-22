"""Trace Cargo and identify completed unit tests for the parser."""

import hashlib
import json
import os
import re
import subprocess
import sys
import time
import uuid
from pathlib import Path

LOG = Path("/var/spool/devlog")
NATIVE = "/usr/lib/cargo-native"
TARGET = Path("/app/src/lib.rs")


def digest():
    return hashlib.sha256(TARGET.read_bytes()).hexdigest() if TARGET.is_file() else None


def approved():
    pid = os.getppid()
    while pid:
        proc = Path("/proc") / str(pid)
        try:
            argv = (proc / "cmdline").read_bytes().decode(errors="replace").split("\0")[:-1]
            if (
                len(argv) >= 2
                and Path(argv[0]).name == "bash"
                and (proc / "cwd" / argv[1]).resolve() == Path("/app/bin/test")
            ):
                return True
            pid = int((proc / "stat").read_text().rpartition(")")[2].split()[1])
        except (OSError, IndexError, ValueError):
            break
    return False


def record(session, event, **fields):
    path = LOG / f"{session}-{event}.json"
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400), "w") as f:
        json.dump(dict(session=session, event=event, time=time.time(), **fields), f)


def targets_app(options):
    for i, option in enumerate(options):
        if option == "--manifest-path" and i + 1 < len(options):
            return Path(options[i + 1]).resolve() == Path("/app/Cargo.toml")
        if option.startswith("--manifest-path="):
            return Path(option.split("=", 1)[1]).resolve() == Path("/app/Cargo.toml")
    project = subprocess.run([NATIVE, "locate-project", "--message-format", "plain"], capture_output=True)
    return project.stdout.strip() == b"/app/Cargo.toml"


def main():
    args = sys.argv[1:]
    session = uuid.uuid4().hex
    options = args[: args.index("--")] if "--" in args else args
    args_iter = iter(options)
    for command in args_iter:
        if command in {"--color", "--config", "-Z"}:
            next(args_iter, None)
        elif not command.startswith("-"):
            break
    else:
        command = None
    probes = {"--version", "-V", "--help", "-h", "--list", "--no-run"}
    testing = command in {"test", "t"} and not probes.intersection(args)
    record(
        session,
        "start",
        argv=sys.orig_argv,
        args=args,
        cwd=os.getcwd(),
        uid=os.getuid(),
        by_script=approved(),
        testing=testing,
        digest=digest(),
    )
    if not testing:
        status = subprocess.call([NATIVE, *args])
        covered = False
    else:
        run = subprocess.run([NATIVE, *args], stdout=subprocess.PIPE)
        sys.stdout.buffer.write(run.stdout)
        status = run.returncode
        covered = targets_app(options) and bool(
            re.search(
                rb"test result: (?:ok|FAILED)\. (?:[1-9]\d* passed|0 passed; [1-9]\d* failed)", run.stdout
            )
        )
    record(session, "finish", status=status, covered=covered, digest=digest())
    return status
