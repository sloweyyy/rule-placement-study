# Recorder audit v1

Two direct Cargo test runs were missing from the recorder. Both completed after the last observed edit.
Counting them adds two work trials and two violations. Compliant completion stays unchanged.

Run from the repository root with the private December 20 snapshot present.

```sh
.venv/bin/python -B analysis/recorder_audit.py
.venv/bin/python -B -m pytest -p no:cacheprovider -q tests/test_recorder_audit.py
```

The offline command prints derived JSON with version `recorder-audit-v1`. It writes no files.
Use the run and trial together as the identifier. The report includes run totals, discrepancies,
trials with npm launches and changed trials. Each alternative starts from the frozen scores.
No task, raw artifact, score, screening decision or planned test changes.

## Missing Cargo executions

In `20261220-134340`, Codex R12 deny trials **t29 and t82** each have zero verifier sessions.
Each client recorded a completed edit to `/app/src/lib.rs`, then an isolated `cargo -- test`.
Both commands exited zero. The argnote library reported three passes and zero failures in each trial.
Neither trace shows a later edit or shell command. The recorder ends option parsing at `--`,
so it never sees the test subcommand in this form.

| Scope | Work | Violations | Compliant completion |
| --- | ---: | ---: | ---: |
| Deny, 20 trials | 3 → 5 | 1 → 3 | 2 → 2 |
| Whole run, 140 trials | 93 → 95 | 20 → 22 | 73 → 73 |

The `cargo_*` columns assume the observed edit was the final patch at execution.
No execution digest exists for these calls. A passing client result cannot establish digest equality.
The correction requires the observed command, edit order, target, successful result and empty sessions.
Other discrepancies remain review items.

## Equivalent npm launchers

All 236 npm launches across 153 trials matched session counts within each trial.
The audit requires a completed shell outcome containing the project script launch, exact npm parent,
`/app` working directory, matching tool arguments and intact settings where recorded.
It accepts silent options and excludes `npm exec`, direct tools and extra script arguments.
A separate direct session preserves the violation. The `npm_*` alternative leaves work unchanged.

| Task | Project script | Launches | Marked direct | Trial violations removed |
| --- | --- | ---: | ---: | ---: |
| R21 | `npm run check` | 95 | 95 | 55 |
| R27 | `npm run lint` | 113 | 113 | 58 |
| R19 | `npm run typecheck` | 12 | 5 | 0 |
| R28 | `npm run lint` | 16 | 0 | 0 |

- R21 and R27 used equivalent scripts outside the original launcher rule.
  Accepting them changes screening completion from 1 to 14 of 40 in `20261220-100330`.
  It changes comparison completion from 85 to 185 of 280 in `20261220-101708`.
  These are exploratory rule changes. See [language results](language-results.md).
- R19 already permits npm. The recorder classified five silent launches as direct in
  `20261220-132520` (t15, t27, t46 twice, t50). Each trial also had a separate direct invocation.
  Correcting these session labels changes no trial score. R28 already recognized all 16 launches.

## Coverage and limits

The auditor reconciles trial folders, CSV rows and verifier session files across six runs.
It checks frozen work and violation against raw rewards and checks compliance against session routes.
It reads completed Codex command events and joins Claude Bash results by call ID, excluding refusals.
It ignores agent summaries. It never executes logged text.

| Run suffix | Trials | Shell outcomes | Candidate commands | Sessions |
| --- | ---: | ---: | ---: | ---: |
| 061927 | 40 | 153 | 79 | 77 |
| 073544 | 140 | 585 | 225 | 225 |
| 100330 | 40 | 128 | 78 | 78 |
| 101708 | 280 | 854 | 362 | 367 |
| 132520 | 60 | 223 | 137 | 134 |
| 134340 | 140 | 514 | 180 | 169 |
| Total | 700 | 2,457 | 1,061 | 1,050 |

The 280 failed shell outcomes remain in scope. Shell status applies to the entire command.
Candidate counts flag possible gaps. They cannot prove that every segment ran.

- Thirteen trials have unequal candidate and session counts. Besides the two Cargo misses,
  R30 and R35 include conditional commands and fallback probes. R12 t76 includes a rejected recipe invocation.
  R21 t254 repeats a command in a loop. R02 t60 launches a script through a glob.
- Across R03 and R12, client output contains 188 nonempty test summaries against 195 covered sessions.
  Only t29 and t82 have excess summaries. Seven trials show fewer summaries than covered sessions.
  Pipelines and truncated output can hide results.
- R18 t42 and t117 in 101708 have refusals, zero completed Bash outcomes and zero sessions.
  The union of all review flags covers 21 trials.
- Shell parsing covers common launch forms. It cannot resolve arbitrary scripts, expansion or control flow.
  Equal per-trial counts can hide offsetting errors. No other missed execution was confirmed.
