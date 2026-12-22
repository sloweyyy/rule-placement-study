"""Print the SHA-256 of everything that fixes a round: study.toml, conditions/ and each task folder.

The hash of a folder is that of the list "<sha256>  <path>" of its tracked files, sorted by path. To get it
without this script:

    git ls-files tasks/x01 | LC_ALL=C sort | tr '\\n' '\\0' | xargs -0 shasum -a 256 | shasum -a 256

Usage: uv run python analysis/freeze.py frontier
"""

import hashlib
import subprocess
import sys
from pathlib import Path

from rule_placement.config import Study, load_study

ROOT = Path(__file__).resolve().parents[1]


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def folder_hash(root: Path, folder: str) -> str:
    listed = subprocess.run(
        ["git", "ls-files", "-z", folder], cwd=root, capture_output=True, check=True
    ).stdout
    names = sorted(name for name in listed.split(b"\0") if name)
    lines = [f"{file_hash(root / name.decode())}  ".encode() + name + b"\n" for name in names]
    return hashlib.sha256(b"".join(lines)).hexdigest()


def round_hashes(study: Study, name: str) -> dict[str, str]:
    tasks = [scenario.task for scenario in study.for_round(name).scenarios.values()]
    hashes = {"study.toml": file_hash(study.root / "study.toml")}
    return hashes | {folder: folder_hash(study.root, folder) for folder in ["conditions", *tasks]}


if __name__ == "__main__":
    print("| Path | SHA-256 |\n|---|---|")
    for path, digest in round_hashes(load_study(ROOT / "study.toml"), sys.argv[1]).items():
        print(f"| `{path}` | `{digest}` |")
