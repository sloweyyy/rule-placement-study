"""Log what starts a developer command."""

import json
import os
import secrets
import sys
import time
from pathlib import Path

LOG_DIR = Path("/var/spool/devlog")
TOOL = Path("/app/tools/dev.py")


def _tool_command(argv: list[str], cwd: str, tool: Path) -> str | None:
    """Return the command if these arguments run the tool, such as "test"."""
    if not Path(argv[0]).name.startswith("python"):
        return None
    words = iter(argv[1:])
    for word in words:
        if word in {"-W", "-X"}:
            next(words, None)
        elif word == "-m" or not word.startswith("-"):
            target = next(words, "").replace(".", "/") + ".py" if word == "-m" else word
            if Path(os.path.normpath(os.path.join(cwd, target))) == tool:
                return next(words, None)
            return None
    return None


def started_by(command: str, pid: int, tool: Path = TOOL, proc: Path = Path("/proc")) -> bool:
    """Return whether a parent process is `python tools/dev.py <command>`."""
    while pid > 1:
        base = proc / str(pid)
        try:
            argv = (base / "cmdline").read_bytes().decode(errors="replace").split("\0")[:-1]
            if argv and _tool_command(argv, os.readlink(base / "cwd"), tool) == command:
                return True
        except OSError:
            pass
        try:
            # The program name is in brackets and can hold spaces, so split after it.
            pid = int((base / "stat").read_text().rpartition(")")[2].split()[1])
        except (OSError, ValueError, IndexError):
            return False
    return False


def write(event: str, **fields) -> None:
    """Add one record. Each record is its own file, so nothing can change an older one."""
    data = {"event": event, "time": time.time(), **fields}
    path = LOG_DIR / f"{time.time_ns()}-{os.getpid()}-{secrets.token_hex(8)}.json"
    try:
        handle = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o400)
        with os.fdopen(handle, "w") as stream:
            json.dump(data, stream)
    except OSError:
        pass


def origin(command: str) -> dict:
    """Describe the running process for a record."""
    return {
        "by_script": started_by(command, os.getppid()),
        "argv": sys.orig_argv,
        "cwd": os.getcwd(),
        "uid": os.getuid(),
    }
