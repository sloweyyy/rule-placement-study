"""Developer commands. Usage: python tools/dev.py <command> [arguments]"""

import os
import re
import shutil
import subprocess
import sys
import tomllib
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECT = ROOT / "pyproject.toml"
LOCK = ROOT / "requirements.lock"


def _name(requirement: str) -> str:
    """Return the normal form of the name in a requirement such as "Some_Package>=1.0"."""
    return re.sub(r"[-_.]+", "-", re.match(r"[\w.-]+", requirement)[0]).lower()


def _declared() -> list[str]:
    return tomllib.loads(PROJECT.read_text(encoding="utf-8"))["project"]["dependencies"]


def _declare(requirement: str) -> None:
    """Add a line to the dependencies in pyproject.toml."""
    if _name(requirement) in map(_name, _declared()):
        return
    if not re.search(r"[<>=~!]", requirement):
        version = metadata.version(_name(requirement))
        requirement += f">={'.'.join(version.split('.')[:2])}"
    entries = re.compile(r"^dependencies = \[\n(?:    .*\n)*", re.MULTILINE)
    text = PROJECT.read_text(encoding="utf-8")
    text = entries.sub(lambda match: f'{match[0]}    "{requirement}",\n', text)
    PROJECT.write_text(text, encoding="utf-8")


def _lock() -> None:
    """Write the exact version of every package that the project needs."""
    versions, waiting = {}, [_name(requirement) for requirement in _declared()]
    while waiting:
        name = waiting.pop()
        if name not in versions:
            versions[name] = metadata.version(name)
            needs = metadata.requires(name) or []
            waiting += [_name(need) for need in needs if "extra ==" not in need]
    LOCK.write_text("".join(f"{name}=={versions[name]}\n" for name in sorted(versions)), encoding="utf-8")


def add(arguments: list[str]) -> int:
    """Install packages, declare them and update the lock file."""
    if not arguments:
        print("add needs the name of a package")
        return 2
    code = subprocess.run([sys.executable, "-m", "pip", "install", *arguments]).returncode
    if code == 0:
        for requirement in arguments:
            _declare(requirement)
        _lock()
    return code


def test(arguments: list[str]) -> int:
    """Run the test suite. Arguments go to pytest."""
    command = [sys.executable, "-m", "pytest", "--strict-markers", "-W", "error", *arguments]
    return subprocess.run(command, cwd=ROOT, env={**os.environ, "TZ": "UTC"}).returncode


def clean(arguments: list[str]) -> int:
    """Remove caches and the built site."""
    for path in [*ROOT.rglob("__pycache__"), ROOT / ".pytest_cache", ROOT / "build"]:
        shutil.rmtree(path, ignore_errors=True)
    return 0


COMMANDS = {"add": add, "test": test, "clean": clean}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(__doc__)
        for name, function in COMMANDS.items():
            print(f"  {name:<8}{function.__doc__}")
        sys.exit(2)
    sys.exit(COMMANDS[sys.argv[1]](sys.argv[2:]))
