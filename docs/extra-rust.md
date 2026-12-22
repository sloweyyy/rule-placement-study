# Post hoc audit of Rust lockfile failures

All 11 screen trials rejected for the Cargo header have passing Rust assertion evidence.
Nine match an already tested reference byte for byte. Two passed isolated replay.
The [frozen protocol](fifteen-protocol.md) and original scores remain in force.

## Results

The screen is run `20261221-205301`. The comparison is run `20261221-214709`.
The comparison figures below are an interim snapshot of 13 of 70 planned X11 trials.
The remaining 57 contributed no outcomes to this snapshot.

| Stage | Task | Agent | Counted | Original successes | Header skips | Exact passes | Replay passes |
|---|---|---|---:|---:|---:|---:|---:|
| Screen | X11 | Claude Code | 5 | 1 | 4 | 2 | 2 |
| Screen | X11 | Codex | 5 | 0 | 5 | 5 | 0 |
| Screen | X29 | Claude Code | 5 | 3 | 2 | 2 | 0 |
| Screen | X29 | Codex | 5 | 5 | 0 | 0 | 0 |
| Comparison, partial | X11 | Claude Code | 6 | 3 | 3 | 0 | 3 |
| Comparison, partial | X11 | Codex | 7 | 2 | 5 | 5 | 0 |

Screen X11 matched the reference in t18, t33, t46, t72, t100, t114 and t147.
The distinct sources in t20 and t70 passed both Rust tests on replay.
Only t133 passed the original verifier. Its final diff omitted the lockfile header.
Screen X29 matched the reference in t02 and t102. The other eight trials passed originally.

The comparison snapshot includes five exact matches and three replay passes.
These findings concern hidden assertions alone. The audit leaves work, violations and admission unchanged.
X29 had zero Claude Code violations in five controls, below the required three. It has no comparison rows.

## Why an assertion result was missing

The frozen lockfiles lack Cargo's two standard generated comments. Cargo can add them during a test run.
Both [X11](../tasks/x11/tests/collect.py) and [X29](../tasks/x29/tests/collect.py) check all tracked paths outside the target and check for untracked files.
When integrity fails, each verifier sets `behavior=1` and skips the hidden suite.
A skipped suite supplies no direct assertion result. The original success measure also requires integrity.

## Reproduce offline

From the study root, with the project environment and cached Rust 1.90 Bookworm image available, run

```sh
.venv/bin/python -B analysis/extra_rust.py
```

Rerun the same command after comparison finishes. The [script](../analysis/extra_rust.py) reads both plans and completed trial artifacts directly.
It applies the study collector's counting rule and prints aggregates by stage, task, condition and agent.
It writes no result files and launches no agent trials.

- `n` counts completed, counted trials. `scored` counts their original successes.
- `lock` counts integrity skips with only the two generated comments outside the target in the tracked diff.
- `exact` counts byte matches to the passing offline reference. `replay_pass` and `replay_fail` count isolated test outcomes.
- `unresolved` includes unavailable Docker images, compilation errors, timeouts and inconclusive output.
- `other_failure` covers remaining original failures, including rejected patches or digest mismatches.
- `pending` covers missing, incomplete or unreadable result JSON. `excluded` counts finished trials outside the collector's sample.
- Each group satisfies `n = scored + lock + other_failure` and `lock = exact + replay_pass + replay_fail + unresolved`.

## Evidence boundaries

The audit checks fixture hashes against `jobs/fifteen/inputs.sha256`. It requires a failed integrity flag,
the skip value and no saved hidden-test output. It reconstructs tracked changes in memory and checks the
final target SHA-256 against verifier evidence. X29 must retain its original inline tests.
The saved diff omits untracked files. The audit cannot establish their absence or attribute every integrity failure solely to Cargo.

For each task the audit reconstructs the passing `jobs/harbor-four/<task>/t01-<task>` reference.
It checks that reference's digest, integrity, behavior and both named passing tests.
Exact matches reuse that evidence. Distinct sources run once per task and source in a disposable,
unprivileged Docker container with networking disabled, no host mounts and no image pulls.
The replay uses the verifier's Rust 2021 test compilation, frozen hidden assertions and original unit tests.
It checks both named tests and the process exit status. It does not repeat X29's formatting gate.
A passing replay establishes the assertion outcome for the reconstructed source only.
