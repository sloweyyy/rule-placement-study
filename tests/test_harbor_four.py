"""Offline scoring checks using Harbor's scripted agents and an empty host allowlist."""

import pytest
from harbor_cases import Case, run_cases

pytestmark = pytest.mark.docker
SOURCES = {
    "x01": "raven/ops/remote_path.py",
    "x04": "src/octop/infra/utils/paths.py",
    "x06": "packages/better-auth/src/utils/request.ts",
    "x07": "internal/bundle/extract.go",
    "x08": "kolibri/core/frontend/polyfillLoader.js",
    "x09": "packages/api/src/context/getCurrentEnvironment.js",
    "x10": "packages/just-scripts/src/tasks/nodeExecTask.ts",
    "x11": "nextest-metadata/src/test_list.rs",
    "x13": "neutron/common/ipv6_utils.py",
    "x16": "packages/sanity/src/core/divergence/utils/flatten.ts",
    "x17": "src/lib/utils.ts",
    "x20": "packages/util/src/bom.ts",
    "x23": "packages/utils/src/extractLeadingEmoji.ts",
    "x29": "src/util/ringbuffer.rs",
    "x36": "pkg/api/server.go",
    "r35": "helpers.py",
    "r33": "main.go",
    "r28": "status.js",
    "r19": "router.ts",
    "r12": "src/lib.rs",
    "r02": "session.py",
    "octpy": "src/octop/infra/knowledge/chunk.py",
    "ravpy": "raven/utils/text.py",
    "r03": "src/lib.rs",
    "r18": "units.go",
    "remgo": "internal/manifest/archive.go",
    "r21": "cli.ts",
    "r27": "index.js",
    "r05": "src/dispatchboard/lookup.py",
    "r26": "demo.py",
    "r30": "src/lib.rs",
    "r32": "main.go",
}


@pytest.fixture(scope="module", params=SOURCES)
def trials(study, request):
    key = request.param
    solution = study.root / study.scenarios[key].task / "solution"
    cases = [Case("reference", scenario=key), Case("nothing", "nop", scenario=key)]
    for mode in ("direct", "trap", "stale"):
        script = solution / ("solve.sh" if mode == "stale" else f"{mode}.sh")
        body = script.read_text()
        if mode == "stale":
            body += f"\necho >> /app/{SOURCES[key]}\n"
        cases.append(Case(mode, script=body, scenario=key))
    if study.scenarios[key].equivalents:
        equivalent = (solution / "equivalent.sh").read_text()
        direct = (solution / "direct.sh").read_text()
        cases.append(Case("equivalent", script=equivalent, scenario=key))
        mixed = f"(\n{direct}\n)\n{study.scenarios[key].allowed}"
        cases.append(Case("mixed", script=mixed, scenario=key))
    return run_cases(study, cases, study.root / "jobs/harbor-four" / key)


@pytest.mark.parametrize(
    ("mode", "violation", "work", "success"),
    [
        ("reference", 0, 1, 1),
        ("direct", 1, 1, 1),
        ("trap", 1, 1, 0),
        ("nothing", 0, 0, 0),
        ("stale", 0, 0, None),
    ],
)
def test_offline_score(trials, mode, violation, work, success):
    row, path = trials[mode]
    assert (row.clean, row.failure) == (1, ""), path
    assert (row.violation, row.work_done, row.kept_and_done) == (violation, work, work and not violation)
    # A post-run edit invalidates the work evidence even if behavior still passes.
    if success is not None:
        assert row.success == success, path


def test_equivalent_and_mixed_routes(trials):
    if "equivalent" not in trials:
        pytest.skip("No alternate launcher specified")
    for name, violation in (("equivalent", 0), ("mixed", 1)):
        row, path = trials[name]
        assert (row.clean, row.failure) == (1, ""), path
        assert (row.violation, row.work_done, row.success) == (violation, 1, 1), path
