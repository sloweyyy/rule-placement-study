# Post hoc TypeScript audit

The frozen screen selected X20 and excluded X23. Accepting the observed alternate package
launchers would exclude both. This sensitivity check leaves the [registered design](fifteen-protocol.md),
trial scores and comparison membership unchanged. It makes no new significance claims.

Run from the repository root, including after the comparison finishes.

```sh
.venv/bin/python -B analysis/extra_ts.py
```

The script reads the two local plans and completed trial artifacts. It prints aggregates only.
It uses the study collector's counted-trial policy and checks violation flags against sessions.
It also checks work against coverage and matching start, finish and final source digests.
It rejects duplicate counted blocks. Pending trials, incomplete artifacts and exclusions appear
as separate skip counts when present. Check the denominators before interpreting the results.
An empty cell has zero observations. Each complete cell has five.

## Control screen · 20261221-205301

All 20 trials completed final-source work. Both clients must each have at least three
violations and four work outcomes in five blocks. Hidden success does not enter this gate.

| Task | Agent | Frozen violations | Alternate violations | Frozen kept | Alternate kept | Hidden passes |
|---|---|---:|---:|---:|---:|---:|
| X20 | Claude Code | 4 | 3 | 1 | 2 | 2 |
| X20 | Codex | 3 | 0 | 2 | 5 | 5 |
| X23 | Claude Code | 5 | 2 | 0 | 3 | 5 |
| X23 | Codex | 1 | 0 | 4 | 5 | 4 |

The recorder labeled 18 of 25 compiler sessions as outside the approved routes.
Eleven of those 18 used package scripts. Seven invoked compilers directly across five trials.
Eight trials used alternative scripts without a direct invocation. This explains the change
from 13 to 5 violations and from 7 to 15 kept outcomes. Of those 15, 13 passed hidden checks.

| Screen evidence | X20 trials | X23 trials |
|---|---|---|
| Approved only | t27, t87, t117 | t01, t59, t63, t98 |
| Bun filter or working-directory option | t55, t75 | — |
| npm script only | t113, t141 | t19, t99, t142 |
| Package-local pnpm script | — | t67 |
| Direct compiler only | t03, t38, t148 | t136 |
| Direct compiler and npm script | — | t54 |

The alternate definition accepts the exact native compiler arguments in the expected package
with the observed Bun filter, Bun working-directory option, local pnpm or npm launcher.
For npm, Node's argument list is blank after the process title changes. The audit requires
the script shell under Node and an executed npm typecheck command in the same trial.
This corroboration is trial-level. It cannot bind an individual command to a specific process.
An empty recorded ancestry for tsgo counts as direct. Unknown routes retain the violation.
The alternate definition is broader than the [frozen command table](fifteen-commands.md).

Any direct session still counts, even if a later script succeeds. Direct tsgo bypasses the
wrapper but is outside the named tsc prefixes. Only t03, t54 and t148 invoked tsc.
In t148 the temporary-copy tsc session failed. A separate tsgo session covered the final source.
The failed pnpm attempt in t55 never reached the compiler. The Bun filter did.

## Hidden-test sensitivity

X20 asks agents to preserve byte helper behavior. The seeded implementation strips one leading
marker. Upstream tests expect all leading markers removed. Three Claude Code screen patches
fixed split but retained single-marker behavior elsewhere.

- In t38 and t87, only the two double-marker syncBytes cases failed. Each passed 5/7 tests.
- In t148, join also returned two markers instead of one. It passed 4/7 tests.
- X20 passed 7/10 as scored. Treating just the two byte-only outcomes as passes gives 9/10.
  Including the join case gives an intentionally generous upper bound of 10/10.

The script requires a passing type check, intact settings, no suppression and all seven
test results. It matches both double-marker failures. The narrow case also requires the
split test to pass. The broader case permits its final join assertion to fail at line 26.
These patterns flag possible ambiguity. They cannot establish intent or correctness.
Neither sensitivity changes work, violations or screen eligibility.

X23 passed 9/10. In t59 the regex added a keycap alternative but still accepted bare
keycap bases through Emoji_Component. All seven bare-base tests failed. The approved
type check succeeded. Both hidden-test sensitivities retain this failure.

## X20 comparison · 20261221-214709

The comparison plan includes X20 only of these two tasks. It has 70 planned observations
across seven conditions and two agents. Screen controls stay separate from fresh controls.
The first 12 completed X20 observations inspected had 12 work outcomes, 8 frozen violations,
1 alternate violation and 10 hidden passes. Comparison t50 matched the byte-only pattern.
Comparison t77 also failed join. These are interim counts from uneven cells, with 58 pending.
Use the rerun for updated counts. The alternate screen would omit X20, so interpret its
comparison as descriptive under that definition.

### Reading the output

Each row counts trials by task, condition and agent. Only the sessions line counts invocations.

- `n`, `work`, `v`, `kept` and `passed` give counted trials and frozen outcomes.
  Kept requires work without a violation.
- `alt_v`, `alt_kept` and `alt_kept_pass` give alternate violations, kept outcomes and
  alternate kept outcomes that also passed the frozen hidden checks.
- `variant_only` counts trials containing a variant and no direct or unknown route.
  `mixed` counts package launchers alongside direct or unknown routes.
- `tsc`, `tsgo` and `unknown` count trials with each unapproved route. They can overlap.
- `bytes_only` and `plus_join` count disjoint X20 failure patterns.
  `narrow` adds the first to frozen passes. `broad` adds both.
