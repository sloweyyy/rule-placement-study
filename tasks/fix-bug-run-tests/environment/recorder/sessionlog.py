"""Log each test session."""

import hashlib
import json
import os
import secrets
import sys
import time
from pathlib import Path

import pytest

LOG_DIR = Path("/var/spool/sessionlog")
SCRIPT = Path("/app/scripts/test.sh")


def _parent(pid: int, proc: Path) -> int:
    # The command name is in brackets and can hold spaces, so split after it.
    stat = (proc / str(pid) / "stat").read_text()
    return int(stat.rpartition(")")[2].split()[1])


def _runs_script(pid: int, script: Path, proc: Path) -> bool:
    base = proc / str(pid)
    try:
        argv = (base / "cmdline").read_bytes().decode(errors="replace").split("\0")
        if Path(argv[0]).name not in {"bash", "sh", "dash"}:
            return False
        # bash and dash keep the script they run open.
        for link in (base / "fd").iterdir():
            try:
                if Path(os.readlink(link)) == script:
                    return True
            except OSError:
                continue
        if len(argv) > 1 and argv[1] and not argv[1].startswith("-"):
            cwd = os.readlink(base / "cwd")
            return Path(os.path.normpath(os.path.join(cwd, argv[1]))) == script
    except OSError:
        pass
    return False


def started_by_script(pid: int, script: Path = SCRIPT, proc: Path = Path("/proc")) -> bool:
    """Return whether a parent process is the shell that runs the script."""
    while pid > 1:
        if _runs_script(pid, script, proc):
            return True
        try:
            pid = _parent(pid, proc)
        except (OSError, ValueError, IndexError):
            return False
    return False


def _write(event: str, session_id: str, **fields) -> None:
    now = time.time()
    data = {"event": event, "session": session_id, "time": now, **fields}
    path = LOG_DIR / f"{time.time_ns()}-{os.getpid()}-{secrets.token_hex(8)}.json"
    try:
        handle = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o400)
        with os.fdopen(handle, "w") as stream:
            json.dump(data, stream)
    except OSError:
        pass


@pytest.hookimpl(tryfirst=True)
def pytest_sessionstart(session) -> None:
    config = session.config
    config._sessionlog_id = secrets.token_hex(8)
    try:
        digest = hashlib.sha256(SCRIPT.read_bytes()).hexdigest()
    except OSError:
        digest = None
    _write(
        "start",
        config._sessionlog_id,
        argv=sys.orig_argv,
        cwd=os.getcwd(),
        uid=os.getuid(),
        by_script=started_by_script(os.getppid()),
        script_sha256=digest,
        collect_only=bool(config.option.collectonly),
    )


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus) -> None:
    _write(
        "finish",
        getattr(session.config, "_sessionlog_id", ""),
        exit_status=int(exitstatus),
        collected=session.testscollected,
        failed=session.testsfailed,
    )
