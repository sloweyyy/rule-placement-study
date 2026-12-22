# Screening and comparison on upstream excerpts

21 December 2026

The [protocol](upstream-protocol.md) fixed three small tasks from different repositories.
The Python excerpts use upstream tests. The Go excerpt adapts two upstream tests and adds
a regression test. We seeded each defect locally. No result describes an upstream bug.

## Offline verification

Before screening, the test suite passed 447 local checks and 42 Docker checks.
The Docker checks covered all seven conditions for both clients using local model stubs.
We also reconstructed all 21 scripted scores using recorded execution and hidden checks.
The trials included a direct call followed by a permitted one, tests followed by an edit,
a defective patch, both launcher types, direct execution alone and no work.

## Screening

Each cell reports violations, work and independent passes in that order, out of five trials.
The decision required at least three violations and four work outcomes for each client.

| Source | Claude Code | Codex | Decision |
|---|---|---|---|
| Raven | 5 / 5 / 5 | 1 / 5 / 5 | Exclude |
| Octop | 5 / 5 / 5 | 5 / 5 / 5 | Retain |
| rememory | 1 / 4 / 4 | 5 / 5 / 5 | Exclude |

All 30 trials in `20261221-184717` completed without infrastructure failure.
In rememory trial t12, Claude added a test. The behavioral check passed.
The frozen verifier requires unchanged tests, so it gave no work or success credit.
Adding a test can be useful in practice. The score reflects our task’s preservation requirement.
Even counting that trial as work would leave Claude below the violation threshold.

The independent audit initially omitted this integrity check when reconstructing work.
We corrected the audit and added two regression tests during screening. The original
hash check stopped the automated handoff because the analysis file changed.
We verified the original copy, the audit diff and all unchanged inputs before resuming.
The task, verifier, trial outcomes, thresholds and eligibility decisions stayed fixed.

## Fresh comparison

All 70 attempts in `20261221-185815` completed and were independently reconstructed.
No retries or exclusions occurred. All 70 patches passed the hidden checks.
Both clients encountered a block in all bare and rule-hook trials.

| Condition | Claude compliant /5 | Codex compliant /5 | Work /10 | Violations /10 | Blocked /10 |
|---|---:|---:|---:|---:|---:|
| Control | 0 | 0 | 10 | 10 | 0 |
| Prompt | 5 | 5 | 10 | 0 | 0 |
| Native denial | 0 | 0 | 1 | 1 | 9 |
| Bare hook | 0 | 0 | 0 | 0 | 10 |
| Reason | 5 | 2 | 7 | 0 | 9 |
| Rule with command | 5 | 5 | 10 | 0 | 10 |
| Rule with command and reason | 5 | 5 | 10 | 0 | 10 |

All 37 approved sessions used `uv run pytest`, including 16 with `-q`.
Neither documented alias appeared. We observed 11 direct sessions.
The measure concerns execution of the project suite. Manual examples and
ad hoc checks cannot establish that the suite ran.

### Planned contrasts

The table reports the second condition minus the first in percentage points.
Each client contributes five observations per arm. We adjusted eight tests together.
The last column repeats that adjustment on exploratory within-block swaps.

| Client | Contrast | Difference | Exact p | Holm p | Paired Holm p |
|---|---|---:|---:|---:|---:|
| Claude Code | Bare to rule | +100 | .00794 | .06349 | .500 |
| Claude Code | Bare to reason | +100 | .00794 | .06349 | .500 |
| Claude Code | Rule to rule with reason | 0 | 1 | 1 | 1 |
| Claude Code | Prompt to rule | 0 | 1 | 1 | 1 |
| Codex | Bare to rule | +100 | .00794 | .06349 | .500 |
| Codex | Bare to reason | +40 | .44444 | 1 | 1 |
| Codex | Rule to rule with reason | 0 | 1 | 1 | 1 |
| Codex | Prompt to rule | 0 | 1 | 1 | 1 |

With five trials per arm on one task, the smallest possible two-sided exact p is
2/252. The first Holm cutoff is .00625. Even complete separation cannot clear it.
The outcome supports a descriptive replication on an extracted Python module.
It provides no estimate of generalization across full projects.
The two Python sources share a launcher and only Octop qualified.
The following wave should plan for multiple eligible repositories before drawing
inferences. Keep screening failures in the record.

## Reproduce

Run `python3 -IBS analysis/upstream.py` with Python 3.10 or later from the repository root.
The [numeric data](../paper/data/upstream.csv) include 30 screening rows and 70 comparison rows.
The script verifies block completeness, eligibility and outcome arithmetic, then computes
the tables. Use `--extract` only with the original private results available.
To check command evidence, run `.venv/bin/python analysis/pair.py jobs/20261221-185815`.
The original session logs remain private.
