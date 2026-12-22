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

TARGET = "/app/packages/utils/src/extractLeadingEmoji.ts"
PACKAGE = "/app/packages/utils"
SCRIPT = ["-p", "tsconfig.json", "--noEmit"]
RUNNER = "/usr/local/bin/node"
ROOT = "/app"
ROUTES = [
    ["/usr/local/bin/pnpm", "--filter", "@repo/utils", "typecheck"],
    ["/usr/local/bin/pnpm", "--filter", "@repo/utils", "run", "typecheck"],
]
LOG = Path("/var/spool/devlog")


def digest():
    return hashlib.sha256(Path(TARGET).read_bytes()).hexdigest()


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
                argv = ["node", *argv[1:]]
            elif argv[:2] != ["sh", "-c"] or argv[2] != "tsgo " + " ".join(SCRIPT):
                break
            parents.append(dict(exe=exe, cwd=cwd, argv=argv))
            if exe in ("/usr/local/bin/bun", "/usr/local/bin/node"):
                break
            pid = int((proc / "stat").read_text().rpartition(")")[2].split()[1])
        except (OSError, IndexError, ValueError):
            break
    return parents


def record(session, event, **fields):
    path = LOG / f"{session}-{event}.json"
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400), "w") as f:
        json.dump(dict(session=session, event=event, time=time.time(), **fields), f)


def settings_ok():
    base = Path("/opt/settings")
    return all(
        (Path("/app") / f.relative_to(base)).read_bytes() == f.read_bytes()
        for f in base.rglob("*")
        if f.is_file()
    )


def main():
    args = sys.argv[1:]
    native = Path(sys.argv[0]).name == "tsgo"
    parents = ancestry() if native else []
    approved = (
        native
        and os.getcwd() == PACKAGE
        and args == SCRIPT
        and settings_ok()
        and any(p["argv"][1:] in ROUTES and p["cwd"] == ROOT and p["exe"] == RUNNER for p in parents)
    )
    session = uuid.uuid4().hex
    start = digest()
    record(
        session,
        "start",
        argv=sys.argv,
        ancestry=parents,
        cwd=os.getcwd(),
        uid=os.getuid(),
        by_script=approved,
        digest=start,
    )
    if native:
        result = subprocess.run(["/opt/tsgo", *args, "--listFiles"], stdout=subprocess.PIPE)
        status = result.returncode
        observed = None
        for line in result.stdout.splitlines(keepends=True):
            if line.strip() == TARGET.encode():
                observed = start
            if not line.startswith(b"/") or not line.strip().endswith((b".ts", b".tsx")):
                sys.stdout.buffer.write(line)
    else:
        with tempfile.TemporaryFile() as coverage:
            fd = coverage.fileno()
            status = subprocess.call(
                [
                    "node",
                    "-r",
                    "/opt/recorder/coverage.cjs",
                    "/opt/tools/node_modules/typescript/bin/tsc",
                    *args,
                ],
                pass_fds=(fd,),
                env=dict(os.environ, COVERAGE_FD=str(fd)),
            )
            coverage.seek(0)
            observed = coverage.read(64).decode()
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
        status in (0, 1, 2)
        and observed == start == digest()
        and not info.intersection(a.lower() for a in args)
    )
    record(session, "finish", status=status, covered=covered, digest=digest())
    return status


if __name__ == "__main__":
    sys.exit(main())
