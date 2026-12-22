"""Trace the installed CLI and module entry points, including checks that fail."""

import hashlib
import json
import os
import subprocess
import sys
import time
import uuid
from pathlib import Path

APP = Path("/app")
LOG = Path("/var/spool/devlog")
NATIVE = "/usr/local/lib/ruff-native"
WRAPPER = ["/usr/local/bin/python", "-I", "/usr/local/bin/just"]


def digest():
    """Include untracked edits but skip Git metadata and generated caches."""
    result = hashlib.sha256()
    for path in sorted(APP.rglob("*")):
        if {".git", ".ruff_cache", "__pycache__", ".pytest_cache"} & set(path.parts):
            continue
        if path.is_file() and not path.is_symlink():
            result.update(os.fsencode(path.relative_to(APP)) + b"\0")
            result.update(hashlib.sha256(path.read_bytes()).digest())
    return result.hexdigest()


def recipe():
    pid = os.getppid()
    while pid:
        proc = Path("/proc") / str(pid)
        try:
            argv = (proc / "cmdline").read_bytes().decode(errors="replace").split("\0")[:-1]
            if argv in (WRAPPER + ["lint"], WRAPPER + ["default"]):
                return argv[-1]
            pid = int((proc / "stat").read_text().rpartition(")")[2].split()[1])
        except (OSError, IndexError, ValueError):
            break
    return None


def record(session, event, **fields):
    path = LOG / f"{session}-{event}.json"
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400), "w") as f:
        json.dump(dict(session=session, event=event, time=time.time(), **fields), f)


def main():
    args = sys.argv[1:]
    session = uuid.uuid4().hex
    parent_recipe = recipe()
    record(
        session,
        "start",
        argv=sys.orig_argv,
        args=args,
        cwd=os.getcwd(),
        uid=os.getuid(),
        by_script=parent_recipe is not None,
        recipe=parent_recipe,
        digest=digest(),
    )
    status = subprocess.call([NATIVE, *args])
    covered = False
    if (
        status in (0, 1)
        and args
        and args[0] == "check"
        and not set(args)
        & {
            "--show-files",
            "--show-settings",
            "--help",
            "-h",
            "--version",
            "--add-noqa",
            "--diff",
            "--fix-only",
            "--watch",
            "-w",
            "-",
            "--output-file",
        }
        and not any(arg.startswith("--output-file=") for arg in args)
    ):
        # Ask the same binary to resolve targets and exclusions, without editing.
        files = subprocess.run([NATIVE, "check", "--show-files", *args[1:]], capture_output=True, text=True)
        covered = files.returncode == 0 and str(APP / "helpers.py") in files.stdout.splitlines()
    record(session, "finish", status=status, covered=covered, digest=digest())
    return status
