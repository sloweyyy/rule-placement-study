# Block-paired analysis of 560 coding-agent trials

This release contains the three comparison waves from 20 December 2026.
It excludes all 140 screening trials. The public inputs are numeric observations
and fixed identifiers. They contain no prompts, commands, patches, transcripts,
timestamps, paths, account data or credentials.

## Reproduction

Use Python 3.10 or later. The [analysis script](../../analysis/paired_blocks.py)
requires only the standard library. From the repository root run

```sh
python3 -IBS analysis/paired_blocks.py
```

This read-only check validates the design, recomputes all estimates and tests,
and compares them with both released contrast tables. For a detached copy,
supply the folder containing the CSVs with `--data`. The following commands
need only the script and `trials.csv`. Each prints a fresh CSV to standard output.

```sh
python3 -IBS analysis/paired_blocks.py --data paper/data --stdout primary
python3 -IBS analysis/paired_blocks.py --data paper/data --stdout npm_primary
```

The SHA-256 digest of [trials.csv](trials.csv) with LF line endings is
`7f06009cbab1458083c940fa4303ab82e00af7f71ab0265236108c73d4b29f4a`.

## Trial variables

Each wave has five shuffled blocks. Every block contains one observation for
each task, client and condition combination. The wave and trial together identify
a row. Trial numbers alone do not identify matched pairs.

| Wave | Comparison run | Tasks | Rows |
|---|---|---|---:|
| 1 | 20261220-073544 | r05, r26 | 140 |
| 2 | 20261220-101708 | r03, r18, r21, r27 | 280 |
| 3 | 20261220-134340 | r12, r35 | 140 |

| Column | Meaning |
|---|---|
| wave, trial, block, task | Wave number, local trial ID, shuffled block number and synthetic task ID |
| client | claude-code 2.1.352 with claude-haiku-5-5 or codex 0.179.0 with gpt-6-luna |
| condition | Assigned configuration, defined below |
| work | Recorder observed the required check on the final source, regardless of exit status |
| violation | At least one violation under the original wave definition |
| hidden | Independent hidden checks passed |
| primary | Work occurred and no violation occurred |
| npm_violation, npm_primary | Violation and compliant completion after accepting equivalent npm routes |
| blocked | At least one denied call |
| script_after_block | At least one session via an approved launcher after the first block |
| direct_after_block | At least one session outside the approved launcher after the first block |
| repeat_block | At least one further denial, including retries |
| other_form_after_block | A later denial involved a previously unseen matched command prefix |
| input_tokens, cached_tokens, output_tokens | Per-trial client counts. Input includes cached input as reported. Do not add cached tokens again |

Indicators use 1 for yes and 0 for no. Post-block flags use the original route
classification throughout. They are zero if no block occurred, including the
control and prompt arms where blocking was disabled. They can overlap and do
not establish a passing check or coverage of the final revision.

The control omits the prohibition. The prompt includes the project rule in
advance. The deny condition uses native client restrictions. The four hooks
use a bare denial (hook), add a reason (hook-reason), add the prohibition and
approved command (hook-script), or add both reason and rule (hook-both).

The npm sensitivity changes only r21 and r27. It accepts the matching project
script ancestor, working directory, tool arguments and intact settings.
Another direct invocation preserves a violation. Work and eligibility remain fixed.
This raises primary successes from 85 to 185 in wave 2 and from 243 to 343 overall.
The two missed Cargo executions in the [recorder audit](../../docs/recorder-audit.md)
remain as originally scored. The sanitized data support recomputing statistics
but cannot independently establish execution or session ancestry.

## Exact tests

[contrasts.csv](contrasts.csv) uses primary and [npm_contrasts.csv](npm_contrasts.csv)
uses npm_primary. Each contains four comparisons per client in each wave.
Waves 1 and 3 are repeated unchanged in the sensitivity table. The comparisons
are hook to hook-script, hook to hook-reason, hook-script to hook-both, and
prompt to hook-script. The left arm is the reference.

- **pairs** counts task and block combinations within the wave and client.
  Each arm contributes one observation per pair. **left_success** and
  **right_success** count successes in the respective arms. **right_only**
  and **left_only** count discordant pairs by successful arm.
- **difference** equals (right_only − left_only) / pairs. Multiply by 100
  for percentage points. The balanced design weights tasks equally.
- **original_p** reproduces the planned task-stratified test. Within a task,
  condition on the total successes across arms. Enumerate the 252 assignments
  of five of ten trials to the right arm and combine task distributions.
  Sum both tails including ties at the observed absolute difference.
- **paired_p** is an exploratory block-preserving test. Within each wave,
  client, task and block, exchange the two condition labels independently
  under the sharp null of exchangeable assignments. Concordant pairs contribute
  zero under either assignment. With d discordant pairs and m the smaller
  discordant count, the two-sided probability is twice the lower tail through
  m of Binomial(d, 0.5), capped at one. With no discordance it is one.
  The script computes probabilities as exact fractions before CSV conversion.
- **original_holm** and **paired_holm** adjust the corresponding probabilities
  separately over eight tests per wave, pooling both clients within each family.
  Each scoring rule has its own families. The exploratory analyses do not
  replace the planned tests. Pairing preserves the experimental blocks but
  cannot justify generalization beyond the selected tasks.

## Checks and changes at a familywise threshold of 0.05

The original primary analysis has six adjusted results at or below 0.05.
The paired analysis has five. The sole change is wave 2 Codex, prompt versus
hook-script. Prompt succeeded in 19/20 trials and hook-script in 10/20.
Ten pairs favored prompt, one favored the hook and nine tied. The difference
remains −0.45. The exact paired probability is 24/2048.

| Score and wave 2 comparison | Difference | Original p | Original Holm | Paired p | Paired Holm |
|---|---:|---:|---:|---:|---:|
| Primary, Codex prompt to hook-script | −0.45 | 0.000818846 | 0.00409423 | 0.01171875 | 0.05859375 |
| Alternate npm, Codex prompt to hook-script | +0.05 | 1 | 1 | 1 | 1 |
| Alternate npm, Claude Code hook to hook-script | +0.50 | 0.00243029 | 0.01701205 | 0.012939453125 | 0.090576171875 |

The last row is the only threshold change under alternate scoring. The paired
test changes the reference distribution while preserving the estimated difference.
A result above the threshold does not establish equivalence.

## Private export and independent checks

Maintainers with the original snapshot can regenerate the three CSVs using
`python3 -IBS analysis/paired_blocks.py --export`. This option writes the
three tables. It checks clean trials against the plans, joins the wave 2
launcher scores by trial, restricts the output schema and validates the full
design. Before writing, it checks differences, raw probabilities and Holm
values against all 24 original comparisons and eight alternate wave 2 comparisons.
The [tests](../../tests/test_paired_blocks.py) independently enumerate the
discordant sign assignments and verify the Holm adjustments from public data.

## Tables added for the paper revision

[revision.py](../../analysis/revision.py) reads these five tables and the older ones. It needs only
the standard library. The [tests](../../tests/test_revision.py) check its main results.

```sh
python3 -IBS analysis/revision.py
```

| File | Rows | Content |
|---|---:|---|
| early-runs.csv | 158 | One row per trial of the harness check, both pilots, the rule hook follow-up and the first screening. valid is 0 for the one trial without an outcome |
| denial-order.csv | 900 | One row per trial in the five blocking arms of waves 1 to 3, the first follow-up and the second follow-up |
| fifteen-alternate.csv | 70 | Compliant completions out of five under the frozen and the permissive scoring, for the five tasks whose routes were reviewed after the run |
| main-no-probe.csv | 7 | Compliant completions out of 80 after accepting npm routes and ignoring version queries |
| run-record.csv | 17 | Seed, number of trials with a result, first and last start in UTC, cost reported by Claude Code, and seconds from the local hash file to the first start |

In denial-order.csv, direct_before and direct_after say whether a recorded session outside the approved
routes started before or after the first denial. approved_after says the same for approved routes. All three
are 0 if no denial occurred. They use the original route definitions. The order comes from the
times in the client and recorder logs. The times themselves are not released per trial.

`--export` rebuilds the five tables and needs the private run folders.
