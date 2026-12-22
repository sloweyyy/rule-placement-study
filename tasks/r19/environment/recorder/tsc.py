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
    return hashlib.sha256(Path("/app/router.ts").read_bytes()).hexdigest()


def ancestry():
    pid = os.getppid()
    parents = []
    while pid and len(parents) < 3:
        proc = Path("/proc") / str(pid)
        try:
            argv = (proc / "cmdline").read_bytes().decode(errors="replace").split("\0")[:-1]
            exe = os.readlink(proc / "exe")
            cwd = os.readlink(proc / "cwd")
            # Only retain relevant runners, never the enclosing agent shell command.
            if exe == "/usr/local/bin/bun":
                argv[0] = "bun"
            elif exe == "/usr/local/bin/node":
                argv = [argv[0].rstrip()]
            elif argv[:2] not in (["sh", "-c"], ["/bin/bash", "/usr/local/bin/npm"]):
                break
            parents.append(dict(exe=exe, cwd=cwd, argv=argv))
            if exe in ("/usr/local/bin/bun", "/usr/bin/bash"):
                break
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
    settings_ok = all(
        (Path("/app") / ref.name).is_file() and (Path("/app") / ref.name).read_bytes() == ref.read_bytes()
        for ref in Path("/opt/settings").iterdir()
    )
    commands = [parent["argv"] for parent in parents]
    npm = (
        commands
        == [
            ["sh", "-c", "tsc -p tsconfig.ci.json"],
            ["npm run typecheck"],
            ["/bin/bash", "/usr/local/bin/npm", "run", "typecheck"],
        ]
        and parents[1]["exe"] == "/usr/local/bin/node"
    )
    bun = commands in ([["bun", "run", "typecheck"]], [["bun", "typecheck"]])
    approved = (
        (npm or bun)
        and os.getcwd() == "/app"
        and all(parent["cwd"] == "/app" for parent in parents)
        and args == ["-p", "tsconfig.ci.json"]
        and settings_ok
    )
    session = uuid.uuid4().hex
    record(
        session,
        "start",
        argv=sys.argv,
        settings_ok=settings_ok,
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
        coverage.seek(0)
        observed = coverage.read(64).decode()
        covered = status in (0, 1, 2) and bool(observed) and not info.intersection(a.lower() for a in args)
    record(session, "finish", status=status, covered=covered, digest=observed or None)
    return status


if __name__ == "__main__":
    sys.exit(main())
