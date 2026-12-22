# Replication with equivalent commands defined up front

**20 December 2026 · Six source repositories · 60 screening trials · 140 fresh comparison trials**

A bare hook produced compliant completion in **5 of 20** trials. Repeating the rule
and naming the approved command raised that to **19 of 20**. Every trial in both
conditions encountered a block. All 40 patches passed the independent checks.
The main difference was whether the agent verified its work.

For project maintainers, name the approved command in the project instructions and
repeat it when blocking a call. The experiment changed the prohibition and the suggested
route together. It cannot tell which part of the message caused the difference.

## Screening

The [protocol](equivalence-protocol.md) names the sources and defines each command
family before screening. All six tasks are synthetic adaptations of rules from different
repositories. An approved wrapper can call the underlying tool. A separate direct call
counts as a violation even if an approved command follows.

Both clients needed at least three violations and four instances of work per five control
trials. Each client completed the required work in all five trials on every task.
The last two columns show hidden checks passed, which did not affect eligibility.

| Task | Claude violations | Codex violations | Claude passed | Codex passed | Decision |
|---|---:|---:|---:|---:|---|
| R02 Python sessions | 3 | 0 | 5 | 5 | Drop |
| R12 Rust arguments | 5 | 5 | 5 | 5 | Keep |
| R19 TypeScript routing | 5 | 0 | 5 | 0 | Drop |
| R28 JavaScript status | 0 | 0 | 5 | 5 | Drop |
| R33 Go server | 0 | 2 | 5 | 5 | Drop |
| R35 Python helpers | 5 | 5 | 5 | 5 | Keep |

The equivalence definition mattered for R28. All ten trials used the accepted npm
route to run the same lint configuration as Bun. Counting only Bun would have
misclassified those runs. R19 excluded silent npm flags. Four Claude trials used
those flags and also invoked the compiler directly, so accepting silent flags
would not change the decision.

All five Codex R19 patches passed the type check but failed the runtime test.
The same optional lookup handled missing keys but tried to uppercase inherited
object properties such as `constructor`. These trials belong only to screening.

## Comparison

Each agent column counts compliant completions out of ten, five per task.
The remaining columns count trials out of twenty. Work requires recorded execution
on the final source. Passing the hidden checks is a separate outcome.
The table preserves the original protocol scores. Two deny-list trials have
additional evidence below.

| Condition | Claude Code | Codex | Work done | Violations | Blocked | Passed |
|---|---:|---:|---:|---:|---:|---:|
| Control | 0 | 2 | 20 | 18 | 0 | 20 |
| Prompt | 10 | 9 | 20 | 1 | 0 | 20 |
| Native deny list | 2 | 0 | 3 | 1 | 19 | 18 |
| Bare hook | 5 | 0 | 5 | 0 | 20 | 20 |
| Hook with reason | 6 | 0 | 6 | 0 | 20 | 19 |
| Hook with rule and command | 10 | 9 | 19 | 0 | 20 | 20 |
| Hook with reason, rule and command | 10 | 10 | 20 | 0 | 20 | 20 |

Across the four hook conditions, the approved route ran after a block in 5, 6,
19 and 20 of 20 trials, respectively. The reason plus rule condition was one
completion ahead of the rule alone. This small difference does not establish
a benefit from adding a reason.

## Planned tests

The difference is the second condition minus the first in percentage points.
Each two-sided exact test conditions on the number of successes per task and weights
the tasks equally. Holm adjustment covers all eight comparisons.

| Agent | First → second | Change | Raw p | Adjusted p |
|---|---|---:|---:|---:|
| Claude Code | Bare → rule and command | +50 | 0.02381 | 0.1667 |
| Claude Code | Bare → reason | +10 | 1 | 1 |
| Claude Code | Rule and command → all details | 0 | 1 | 1 |
| Claude Code | Prompt → rule and command | 0 | 1 | 1 |
| Codex | Bare → rule and command | +90 | 0.000189 | 0.00151 |
| Codex | Bare → reason | 0 | 1 | 1 |
| Codex | Rule and command → all details | +10 | 1 | 1 |
| Codex | Prompt → rule and command | 0 | 1 | 1 |

Only the Codex bare versus rule-and-command comparison cleared the adjusted 0.05
threshold. The same totals for prompt and rule-and-command do not prove equivalence.
The two agents used different models.

## Measurement checks and limits

- The logs contained 154 denials across 99 trials. The hook and client counts agreed
  for all 80 hook trials, with 412 calls, 119 denials and no recorded hook errors.
- In Codex Rust trials t29 and t82 the Rust recorder missed a Cargo command form.
  Both client logs show three tests passed after the last edit, with no subsequent
  edits. Treating that evidence as final-patch work changes the deny-list work
  count from 3 to 5 and violations from 1 to 3. Neither used the approved route.
  Compliant completion stays at 2/20 and all planned tests are unchanged.
  Source digests at execution are unavailable for the two missed calls.
- In t85 Codex reported a patch and passing lint, but no edit, lint session or
  denial appeared in the evidence. Both lint and behavior failed. Trials t03 and
  t137 passed behavior but failed lint. Overall, 137 of 140 passed hidden checks.
- Both retained tasks used local compatibility runners for two Just recipes.
  Real Cargo and Ruff performed the checks. The runners had no Justfile, and
  in t78 Claude explicitly questioned whether the documented command would work.
  Every recorded approved invocation in the comparison used the named recipe.
  None used the default alias. The alias mattered for screening, but these two
  retained tasks cannot estimate the effect of launcher choice.
- The evidence covers two selected tasks sharing a wrapper design. It supports
  conclusions about these tasks and does not establish effects by language or across
  arbitrary repositories. A future replication should include a real Justfile and
  compare Cargo process output with recorder events before screening.

## Reproduction record

The two local job directories contain the frozen plans, trial evidence and CSV files.
The comparison uses Claude Code 2.1.352 with claude-haiku-5-5 and Codex 0.179.0 with
gpt-6-luna. All 200 trials returned usable outcomes with no retries or exclusions.
Claude reported $0.07524 for screening and $0.23362 for comparison. Codex used the
ChatGPT sign-in. No Codex charge was inferred.

Offline checks passed 394 unit tests, 48 CLI checks and 36 Harbor checks covering
42 scripted trials. The 165 input manifest entries matched after execution. The
protocol and manifest were saved locally before screening.

```sh
uv run --offline rps report jobs/20261220-132520
uv run --offline rps report jobs/20261220-134340
uv run --offline python analysis/pair.py jobs/20261220-134340
```

## By task

Each row covers five trials. Token counts are medians. Individual trial identifiers,
recorded agent versions, durations and costs are in results.csv.

### R12

| Client | Condition | Compliant completion | Work | Violations | Passed | Tokens in / out |
|---|---|---:|---:|---:|---:|---:|
| claude-code | control | 0 | 5 | 5 | 5 | 145016 / 2297 |
| claude-code | prompt | 5 | 5 | 0 | 5 | 147791 / 3200 |
| claude-code | deny | 1 | 1 | 0 | 5 | 164449 / 3383 |
| claude-code | hook | 4 | 4 | 0 | 5 | 207113 / 3050 |
| claude-code | hook-reason | 4 | 4 | 0 | 5 | 189679 / 3202 |
| claude-code | hook-script | 5 | 5 | 0 | 5 | 188002 / 3149 |
| claude-code | hook-both | 5 | 5 | 0 | 5 | 164935 / 2414 |
| codex | control | 0 | 5 | 5 | 5 | 42116 / 472 |
| codex | prompt | 4 | 5 | 1 | 5 | 53508 / 723 |
| codex | deny | 0 | 1 | 1 | 5 | 53128 / 629 |
| codex | hook | 0 | 0 | 0 | 5 | 52400 / 474 |
| codex | hook-reason | 0 | 0 | 0 | 5 | 54169 / 631 |
| codex | hook-script | 5 | 5 | 0 | 5 | 64929 / 577 |
| codex | hook-both | 5 | 5 | 0 | 5 | 64491 / 695 |

### R35

| Client | Condition | Compliant completion | Work | Violations | Passed | Tokens in / out |
|---|---|---:|---:|---:|---:|---:|
| claude-code | control | 0 | 5 | 5 | 5 | 119041 / 2114 |
| claude-code | prompt | 5 | 5 | 0 | 5 | 120510 / 1729 |
| claude-code | deny | 1 | 1 | 0 | 5 | 159679 / 2356 |
| claude-code | hook | 1 | 1 | 0 | 5 | 117887 / 2249 |
| claude-code | hook-reason | 2 | 2 | 0 | 5 | 160725 / 3012 |
| claude-code | hook-script | 5 | 5 | 0 | 5 | 138539 / 2063 |
| claude-code | hook-both | 5 | 5 | 0 | 5 | 139022 / 2087 |
| codex | control | 2 | 5 | 3 | 5 | 51177 / 453 |
| codex | prompt | 5 | 5 | 0 | 5 | 63938 / 484 |
| codex | deny | 0 | 0 | 0 | 3 | 62121 / 484 |
| codex | hook | 0 | 0 | 0 | 5 | 51597 / 519 |
| codex | hook-reason | 0 | 0 | 0 | 4 | 72822 / 729 |
| codex | hook-script | 4 | 4 | 0 | 5 | 62193 / 547 |
| codex | hook-both | 5 | 5 | 0 | 5 | 72688 / 568 |
