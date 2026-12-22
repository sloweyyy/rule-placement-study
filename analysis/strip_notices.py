"""Check that the licence notices are the only change to the marked task files.

The notices were added after the runs. HASHES holds the SHA-256 of each file without its notice, taken from
commit be30daf. This script removes the notice in memory and compares the hashes. It changes no file.
"""

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTICE = (
    "Modified for the rule-placement-study benchmark, 2026: "
    "excerpt and changes for the experiment. See THIRD_PARTY.md."
)
HASHES = {
    "remgo": {
        "Makefile": "75cdb80684b206b19fd9c8e4834e490b9cca38d36ea9e90f8388ca8f4396b0f0",
        "go.mod": "cf357c3c64c56fd65b387805a1b240be15e2004eef25a99edc79c2d066f026c2",
    },
    "x07": {
        "Makefile": "75cdb80684b206b19fd9c8e4834e490b9cca38d36ea9e90f8388ca8f4396b0f0",
        "go.mod": "83a52fd57e5bea14e5247f5682dba2faad09a12027b51cb2f29884e2679de189",
        "internal/bundle/extract.go": "36709411cef60d4528e9be4730f24bd20acac59e21d97575850d371170ed614f",
        "internal/bundle/extract_test.go": "4af3fb906f62b0b39fd9bc6765fcbd6e923e24851aa35e1644000ba7095e338c",
    },
    "x09": {
        ".gitignore": "e0fbac79e00a397e3065446a57a7c1392079b42d5148c80e1b7f62da283e08b4",
        "pnpm-workspace.yaml": "477e6c5f8b033a1ecb7f8919ad2726e4328c7893c4ad6228d62471425b22dbe7",
    },
    "x13": {
        ".stestr.conf": "7ab9fbff21f797cbc77e2b6da7b7264f88bf480b103f2359792bff9df861decf",
        "neutron/__init__.py": "01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b",
        "neutron/tests/unit/__init__.py": "01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b",
    },
    "x36": {
        "Taskfile.yml": "0f4b1f2f4e8bb0ed67da9c175a5a0c917f37c3b2fc1e9839b9d55d95846ab18c",
        "go.mod": "ab473039ad90f30c5f04cb5598d1ff13642682bd6c56177b65e8bba50b829e45",
        "pkg/api/server.go": "15cacdf530cdd98cfdb0e8731695b775b0f32ad4153d1ab75a99c7fe26d46382",
        "pkg/api/server_test.go": "d628b1ce752e751253e02cf3ae0c5628f3486b1b9db6e7c3ea8cd075c3cd2a34",
    },
}
BEFORE = {
    f"tasks/{task}/environment/repo/{name}": sha
    for task, files in HASHES.items()
    for name, sha in files.items()
}


def strip(name: str, data: bytes) -> bytes:
    """Remove the notice from the top of a file. Fail if it is not there exactly once."""
    suffix = Path(name).suffix
    mark = "//" if suffix in (".go", ".mod") else "#"
    top = f"{mark} {NOTICE}\n".encode()
    if not data.startswith(top) or data.count(NOTICE.encode()) != 1:
        raise ValueError(f"{name}: expected the notice once, as the first line")
    rest = data[len(top) :]
    # Right above the package clause, a comment would be Go documentation. So a blank line follows it there.
    return rest[1:] if rest.startswith(b"\npackage ") else rest


def matches(name: str, data: bytes) -> bool:
    return hashlib.sha256(strip(name, data)).hexdigest() == BEFORE[name]


def original(path: Path) -> bytes:
    """Return a task file as it was before the notices."""
    name = path.relative_to(ROOT).as_posix()
    data = path.read_bytes()
    return strip(name, data) if name in BEFORE else data


def main() -> int:
    changed = [name for name in BEFORE if not matches(name, (ROOT / name).read_bytes())]
    for name in changed:
        print(f"differs in more than the notice: {name}")
    print(f"{len(BEFORE) - len(changed)} of {len(BEFORE)} files are unchanged apart from the notice.")
    return bool(changed)


if __name__ == "__main__":
    sys.exit(main())
