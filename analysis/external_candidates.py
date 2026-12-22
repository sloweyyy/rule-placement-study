"""Static Git evidence only. No checkout, package manager, shell or upstream execution."""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path
from typing import NamedTuple

# Repository, census commit, rule file, one-based line.
PINS = {
    "01": ("EverMind-AI/Raven", "9f0e2507814c806191c1bad78f4526c587e6a92b", "AGENTS.md", 393),
    "04": ("TencentCloud/Octop", "f79015b078c4d5d4c309a1bf6f3cd39ac06cc18f", "AGENTS.md", 349),
    "06": (
        "better-auth/better-auth",
        "6c48290c991d396829ca70fa1709bcce75175022",
        "AGENTS.md",
        19,
    ),
    "07": ("eljojo/rememory", "4f4aee3051fc4dd49f02f165edbe498aa2c8be4f", "AGENTS.md", 121),
    "08": ("learningequality/kolibri", "3270adc2406a1ab001d91355ddc04739bd8fe8b7", "AGENTS.md", 169),
    "09": ("lowdefy/lowdefy", "c2e0642db639ac8a64964324bf01bef3055ffc2a", "CLAUDE.md", 361),
    "10": ("microsoft/just", "c87d5059afa7a001475321915ac9df364f154e47", "AGENTS.md", 37),
    "11": ("nextest-rs/nextest", "6c2ab7e669761d9ef063bf00b2440c0fb5cca1ac", "AGENTS.md", 156),
    "13": ("openstack/neutron", "152dcdf849341f07374398ab12693132efd73ca9", "AGENTS.md", 15),
    "14": ("recyclarr/recyclarr", "604afc909a44e1414567644d7c4fadf22d3be354", "AGENTS.md", 292),
    "15": ("restatedev/restate", "954797e4a36cf146ab4261cf0b6622375d1f5ae6", "AGENTS.md", 6),
    "16": ("sanity-io/sanity", "ded58c4d5e6e0c4e4dbb6b9087127e4d073b4f50", "AGENTS.md", 144),
    "17": ("thunderbird/thunderbolt", "6585c52a7da7dd9ae0f8fbf936081104253f9739", "AGENTS.md", 51),
    "20": ("anomalyco/opencode", "bc5ebf00a4c169ece10f276e6ce02eaf18c326e6", "AGENTS.md", 174),
    "22": ("getsentry/sentry", "8acd0385e3441370e67692dfe360786fee94369e", "AGENTS.md", 79),
    "23": ("latitude-dev/latitude-llm", "6fc4d4f2815192034e485ba93847650ed66b5440", "AGENTS.md", 15),
    "24": ("monkeytypegame/monkeytype", "0addedb354354216f74b002a2235303e38856ef4", "AGENTS.md", 6),
    "25": ("tldraw/tldraw", "dd116535b138520d560c9881ad095ab782dc74c7", "AGENTS.md", 9),
    "29": ("darkrenaissance/darkfi", "dd6520eb5b851fe01d1c58a77824f8329cdab79d", "AGENTS.md", 32),
    "31": ("rivet-dev/rivet", "aa8800bb908c99b41e0f39e3b1bb95ca0c7ac290", "CLAUDE.md", 67),
    "34": ("werf/werf", "92f6abfb2261b57046c7bb095e6682efc9b5aefd", "AGENTS.md", 68),
    "36": ("stacklok/toolhive", "60bfed8b85546d2c6c925de537e01093aa2ec480", "CLAUDE.md", 28),
}


class Check(NamedTuple):
    license_id: str
    command: str
    dependencies: str
    route: tuple[str, str]
    target: tuple[str, str]
    test: tuple[str, str] | None = None
    cwd: str = "."
    license_file: str = "LICENSE"


CHECKS = {
    "01": Check(
        "Apache-2.0",
        "uv run pytest tests/test_ops_remote_path.py::test_a_local_path_is_left_to_this_computer",
        "uv.lock",
        ("pyproject.toml", "[tool.pytest.ini_options]"),
        ("raven/ops/remote_path.py", "def looks_remote"),
        ("tests/test_ops_remote_path.py", "def test_a_local_path_is_left_to_this_computer"),
    ),
    "04": Check(
        "MIT",
        "uv run pytest tests/unit/test_paths.py::test_root_paths",
        "uv.lock",
        ("pyproject.toml", "[tool.pytest.ini_options]"),
        ("src/octop/infra/utils/paths.py", "class PathLayout"),
        ("tests/unit/test_paths.py", "def test_root_paths"),
    ),
    "06": Check(
        "MIT",
        "vitest run packages/better-auth/src/utils/request.test.ts -t "
        "'returns a bodyless request when cloning throws'",
        "pnpm-lock.yaml",
        ("vitest.config.ts", "projects:"),
        ("packages/better-auth/src/utils/request.ts", "function safeCloneRequest"),
        ("packages/better-auth/src/utils/request.test.ts", "returns a bodyless request when cloning throws"),
        license_file="LICENSE.md",
    ),
    "07": Check(
        "Apache-2.0",
        "make test",
        "go.sum package-lock.json",
        ("Makefile", "go test -v ./..."),
        ("internal/bundle/extract.go", "func ExtractShareFromZip"),
        ("internal/bundle/extract_test.go", "func TestExtractShareFromZip_NotAZip"),
    ),
    "08": Check(
        "MIT",
        "pnpm test-jest --runInBand --runTestsByPath kolibri/core/frontend/__tests__/polyfillLoader.spec.js",
        "pnpm-lock.yaml",
        ("package.json", '"test-jest":'),
        ("kolibri/core/frontend/polyfillLoader.js", "var hasAllMethods"),
        ("kolibri/core/frontend/__tests__/polyfillLoader.spec.js", "writes a polyfill"),
    ),
    "09": Check(
        "Apache-2.0",
        "pnpm --filter=@lowdefy/api test --runInBand --runTestsByPath "
        "src/context/getCurrentEnvironment.test.js --no-coverage",
        "pnpm-lock.yaml",
        ("packages/api/package.json", '"test":'),
        ("packages/api/src/context/getCurrentEnvironment.js", "function getCurrentEnvironment"),
        ("packages/api/src/context/getCurrentEnvironment.test.js", "returns null without config"),
    ),
    "10": Check(
        "MIT",
        "yarn test --runInBand --runTestsByPath src/tasks/__tests__/nodeExecTask.test.ts",
        "yarn.lock",
        ("packages/just-scripts/package.json", '"test":'),
        ("packages/just-scripts/src/tasks/nodeExecTask.ts", "function nodeExecTask"),
        ("packages/just-scripts/src/tasks/__tests__/nodeExecTask.test.ts", "merges env"),
        "packages/just-scripts",
    ),
    "11": Check(
        "MIT OR Apache-2.0",
        "cargo nextest run --locked -p nextest-metadata --lib test_binary_id_ord",
        "Cargo.lock",
        ("nextest-metadata/Cargo.toml", 'name = "nextest-metadata"'),
        ("nextest-metadata/src/test_list.rs", "impl Ord for RustBinaryId"),
        ("nextest-metadata/src/test_list.rs", "fn test_binary_id_ord"),
        license_file="LICENSE-MIT LICENSE-APACHE",
    ),
    "13": Check(
        "Apache-2.0",
        "stestr run neutron.tests.unit.common.test_ipv6_utils.TestValidIpv6URL.test_valid_ipv6_url",
        "test-requirements.txt requirements.txt",
        ("tox.ini", "stestr run {posargs}"),
        ("neutron/common/ipv6_utils.py", "def valid_ipv6_url"),
        ("neutron/tests/unit/common/test_ipv6_utils.py", "def test_valid_ipv6_url"),
    ),
    "16": Check(
        "MIT",
        "pnpm vitest run --project=sanity packages/sanity/src/core/divergence/utils/flatten.test.ts",
        "pnpm-lock.yaml",
        ("packages/sanity/vitest.config.mts", "environment: 'jsdom'"),
        ("packages/sanity/src/core/divergence/utils/flatten.ts", "function* flattenObject"),
        ("packages/sanity/src/core/divergence/utils/flatten.test.ts", "should flatten simple objects"),
    ),
    "17": Check(
        "MPL-2.0",
        "bun test ./src/lib/compute-wall-clock-time.test.ts",
        "bun.lock",
        ("bunfig.toml", "preload ="),
        ("src/lib/utils.ts", "const computeWallClockTime"),
        ("src/lib/compute-wall-clock-time.test.ts", "returns 0 for empty intervals"),
    ),
    "20": Check(
        "MIT",
        "bun typecheck",
        "bun.lock",
        ("packages/util/package.json", '"typecheck":'),
        ("packages/util/src/bom.ts", "function split"),
        cwd="packages/util",
    ),
    "23": Check(
        "MIT",
        "pnpm --filter @repo/utils typecheck",
        "pnpm-lock.yaml",
        ("packages/utils/package.json", '"typecheck":'),
        ("packages/utils/src/extractLeadingEmoji.ts", "function extractLeadingEmoji"),
    ),
    "29": Check(
        "AGPL-3.0-only",
        "make fmt",
        "Cargo.lock",
        ("Makefile", "$(CARGO) +nightly fmt --all"),
        ("src/lib.rs", "pub mod error"),
        license_file="LICENSE.md",
    ),
    "36": Check(
        "Apache-2.0",
        "task lint",
        "go.sum",
        ("Taskfile.yml", "golangci-lint run --allow-parallel-runners ./..."),
        ("pkg/api/server.go", "func NewServerBuilder"),
    ),
}


def inspect(key, cache, fetch):
    repo, sha, rule, number = PINS[key]
    directory = cache / key
    url = f"https://github.com/{repo}"

    def git(*args):
        return subprocess.check_output(
            ["git", f"--git-dir={directory}", *args],
            cwd=cache,
            env={
                "HOME": str(cache),
                "PATH": "/usr/bin:/bin:/opt/homebrew/bin",
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": "/dev/null",
                "GIT_TERMINAL_PROMPT": "0",
            },
        )

    if fetch:
        git("init", "--bare", "-q")
        git("fetch", "--depth=1", "--no-tags", "-q", url + ".git", sha)
    if git("rev-parse", "--verify", sha + "^{commit}").decode().strip() != sha:
        raise ValueError(repo)

    def evidence(path, marker):
        lines = git("cat-file", "blob", f"{sha}:{path}").decode().splitlines()
        if isinstance(marker, int):
            line = marker
        else:
            line = next((n for n, value in enumerate(lines, 1) if marker in value), None)
            if line is None:
                raise ValueError((repo, path, marker))
        return {"url": f"{url}/blob/{sha}/{path}#L{line}", "text": lines[line - 1]}

    row = {"id": "R" + key, "repository": repo, "revision": sha, "rule": evidence(rule, number)}
    if key == "36":
        row["additional_rule"] = evidence(rule, 16)
    if key not in CHECKS:
        return row
    check = CHECKS[key]
    row.update(
        command=check.command,
        cwd=check.cwd,
        license=check.license_id,
        route=evidence(*check.route),
        target=evidence(*check.target),
    )
    if check.test:
        row["test"] = evidence(*check.test)
    for field, files in [("licenses", check.license_file), ("dependencies", check.dependencies)]:
        row[field] = {
            path: git("rev-parse", "--verify", f"{sha}:{path}").decode().strip() for path in files.split()
        }
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--cache", type=Path, help="Offline bare Git directories named 01, 04, etc.")
    source.add_argument("--fetch", action="store_true", help="Anonymous shallow reads in temporary storage")
    parser.add_argument("--check", action="store_true", help="Compare without writing")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        cache = args.cache.resolve() if args.cache else Path(tmp)
        rows = [inspect(key, cache, args.fetch) for key in PINS]
    selected = [r for r in rows if "command" in r]
    if len({r["repository"].split("/")[0].lower() for r in selected}) != 15:
        raise ValueError("Expected 15 distinct owners")
    data = {
        "verification": "static only",
        "candidates": selected,
        "rule_only": [r for r in rows if "command" not in r],
    }
    output = Path(__file__).resolve().parents[1] / "jobs/external/candidates.json"
    content = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if output.read_text(encoding="utf-8") != content:
            raise SystemExit("Manifest differs")
    else:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(content, encoding="utf-8")
    print(f"{len(rows)} rules, {len(selected)} candidates, no project commands run")


if __name__ == "__main__":
    main()
