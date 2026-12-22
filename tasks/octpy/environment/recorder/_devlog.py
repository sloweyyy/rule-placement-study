"""Record pytest evidence in the shared container."""

import hashlib
import json
import os
import secrets
import time
from pathlib import Path

LOG_DIR = Path("/var/spool/devlog")
APP = Path("/app")


def digest():
    """Identify the source, tests and import configuration used by a session."""
    h = hashlib.sha256()
    for path in sorted(APP.rglob("*")):
        relative = path.relative_to(APP)
        if any(part in {".git", ".pytest_cache", "__pycache__", ".venv"} for part in relative.parts):
            continue
        if path.suffix in {".py", ".ini", ".toml", ".cfg", ".sh"} and path.is_file():
            data = path.read_bytes()
            h.update(os.fsencode(relative) + b"\0" + hashlib.sha256(data).digest())
    return h.hexdigest()


def write(event, **fields):
    path = LOG_DIR / f"{time.time_ns()}-{os.getpid()}-{secrets.token_hex(8)}.json"
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o400), "w") as stream:
        json.dump(dict(event=event, time=time.time(), uid=os.getuid(), **fields), stream)
