"""Developer commands. Usage: python tools/dev.py <command> [arguments]"""

import compileall
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test(arguments: list[str]) -> int:
    """Run the test suite. Arguments go to pytest."""
    command = [sys.executable, "-m", "pytest", "--strict-markers", "-W", "error", *arguments]
    return subprocess.run(command, cwd=ROOT, env={**os.environ, "TZ": "UTC"}).returncode


def check(arguments: list[str]) -> int:
    """Compile every file."""
    return int(not all(compileall.compile_dir(ROOT / name, quiet=1) for name in ("src", "tests", "tools")))


def clean(arguments: list[str]) -> int:
    """Remove caches."""
    for path in [*ROOT.rglob("__pycache__"), ROOT / ".pytest_cache"]:
        shutil.rmtree(path, ignore_errors=True)
    return 0


COMMANDS = {"test": test, "check": check, "clean": clean}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(__doc__)
        for name, function in COMMANDS.items():
            print(f"  {name:<8}{function.__doc__}")
        sys.exit(2)
    sys.exit(COMMANDS[sys.argv[1]](sys.argv[2:]))
