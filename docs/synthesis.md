# Exploratory synthesis of the three December 20 comparisons

On eight screened tasks, compliant completion rose from **12/80 with a bare hook
to 59/80 with the rule and command in the denial**. Seven task averages improved.
One tied. The message changed two things together, so the gain cannot be attributed
to naming the command alone. Prompting in advance yielded 78/80. How close the
detailed denial came to prompting depends heavily on which launchers count.

## Independent checks

The [script](../analysis/synthesis.py) uses only the standard library. From the repository root run

```sh
.venv/bin/python -B analysis/synthesis.py
.venv/bin/python -B -m pytest -p no:cacheprovider -q tests/test_synthesis.py
```

The script reads the plans for 20261220-073544, 20261220-101708 and 20261220-134340.
It checks five complete blocks per wave, with 560 distinct planned observations in total.
No screening observations enter. It compares verifier rewards with trial results,
rebuilds compliant completion as work on the final patch without a violation,
and reads token usage from trial results. It relies on the recorded verifier labels.
It does not rerun hidden tests or independently establish recorder coverage.

All trial scores checked, the four outcome totals and two token medians in each
of 112 cells, and all 32 contrast rows agreed with the saved files. For each task,
the independent exact calculation enumerates all 252 ways to assign five of ten
observations to the second arm. It combines task distributions and counts both
tails including ties. This reproduces the planned conditional tests, which assume
exchangeability within task and client and do not condition on block.

Holm correction covers eight tests per wave. Six original comparisons cleared
0.05, and the same six survived an exploratory Holm correction across all 24.
The bare-to-detailed gain cleared it for Claude Code in waves one and two and
Codex in waves two and three. The other two were prompt-to-detailed losses for
both clients in wave two. Neither loss cleared the separate eight-test npm
correction. These tests concern repeat trials on the selected tasks.
See the [first](pair-results.md), [second](language-results.md) and
[third](equivalence-results.md) reports for their separate protocols.

## Cross-wave differences

Each cell contributes its five-trial mean. Subtract the first arm from the second
within each task and client. For the combined column, average both clients inside
each task before taking the mean across tasks. Wave weights are 2/8, 4/8 and 2/8.
The table shows percentage points under each wave's original scoring.

| Change | Claude Code | Codex | Combined | Approx. 95% task interval |
|---|---:|---:|---:|---:|
| Bare → rule and command | +60 | +57.5 | +58.75 | +28.6 to +88.9 |
| Bare → reason | +22.5 | +5 | +13.75 | −5.7 to +33.2 |
| Rule and command → add reason | −2.5 | +2.5 | 0 | −6.3 to +6.3 |
| Prompt → rule and command | −22.5 | −25 | −23.75 | −61.1 to +13.6 |

Intervals use the sample SD of the paired task differences divided by √8,
with a Student t multiplier on seven degrees of freedom. This keeps repeats and
both clients together. Leaving out one task at a time gave +52.9 to +67.1 points
for the first row. Its client intervals were +26.6 to +93.4 and +21.3 to +93.7.

These are pointwise exploratory intervals. Their interpretation assumes independent
tasks with roughly normal differences. Eight bounded observations, shared tools,
and selection for frequent control violations make that approximation fragile.
The clients used different models. Neither client rankings nor effects in an
unscreened repository population follow. A small difference cannot establish equivalence.

For the first row, work rose from 30 to 78 trials, violations from 18 to 19,
and hidden passes from 76 to 79 out of 80. The hidden-pass difference was
+3.75 points (−2.5 to +10.0). The large change was in doing the required work.

## Scoring and repeated command families

For R21 and R27, the alternate score accepts the exact npm script ancestor
(`npm run check` or `npm run lint`), expected tool argument suffix and /app
working directory with intact settings. Any other direct session still violates
the rule. The audit recomputes this from sessions and checks the launcher table.
Wave three retains its predefined equivalents throughout.

| Scoring | Bare | Detailed | Prompt | Detailed minus bare | Detailed minus prompt |
|---|---:|---:|---:|---:|---:|
| Original | 12/80 | 59/80 | 78/80 | +58.75 | −23.75 |
| Accept npm | 29/80 | 76/80 | 78/80 | +58.75 | −2.5 |
| Omit R21 and R27 | 12/60 | 58/60 | 58/60 | +76.67 | 0 |

Both hook arms gained eight completions on R21 and nine on R27. The prompt
arm gained none. With npm accepted, the detailed-minus-prompt interval spans
−9.9 to +4.9 points. Omitting those tasks changes the target set and gives
+59.5 to +93.8 points for detailed minus bare (six clusters, five degrees of freedom).
This sensitivity uses comparison data only. It does not reselect tasks from screening.

The detailed-minus-bare gains were +65, +50 and +70 points by wave.
Cargo test gained +90 on R03 and +60 on R12. Ruff gained +60 on R26 and
+80 on R35. These pairs share a tool but change project, launcher and wave.
Two examples per family cannot separate those factors. R05 and R18 gained
+70 and +100. R21 and R27 gained +10 and zero under either score.

## Token use

Mean reported tokens per trial for rule and command minus bare, including
cached input as reported. Parentheses give the same paired task intervals.
The token counts include trials that omitted work.

| Client | Input change | Output change |
|---|---:|---:|
| Claude Code | −3,056 (−29,794 to +23,683) | −149 (−497 to +199) |
| Codex | +1,517 (−4,782 to +7,817) | +18 (−44 to +81) |

Both directions remain plausible. Client accounting differs. These figures
cannot establish cost savings.

## Planning a new comparison

Choose a minimum meaningful paired difference δ before collecting fresh tasks.
For a two-sided family error rate of 0.05, use the normal approximation
`ceil(((z(1 − .025/m) + z(power)) × SD / δ)²)`. Here m is the number of tests
with Bonferroni correction. SD describes observed task differences including
repeat noise at the intended replication level. The first combined contrast
had SD 36 points. The following scenarios target **10 points**.

| Assumed SD in points | One test, 80% | One test, 90% | Eight tests, 80% | Eight tests, 90% |
|---|---:|---:|---:|---:|
| 15 | 18 | 24 | 29 | 37 |
| 25 | 50 | 66 | 80 | 101 |
| 40 | 126 | 169 | 205 | 259 |

Entries count independent eligible tasks. At five repeats and two clients,
50 tasks require 1,000 comparison trials for two arms or 3,500 for seven.
Allow separately for screening and attrition. Extra repeats do not create new
task clusters. The approximation can understate requirements for small samples.
Validate against the planned sampling scheme and test before fixing a sample size.
These scenarios give no retrospective power claim.

## Local outputs

The script writes only under `jobs/synthesis/`. Rates and differences use
fractions except for tokens. Blank interval endpoints indicate zero observed
dispersion. The extra 24-test adjustment applies only to original rows.

- `audit.csv` contains reconstructed exact tests and adjustments.
- `cells.csv` contains five-trial counts, token totals and medians.
- `effects.csv` contains paired estimates, task intervals and leave-one-out ranges.
- `breakdown.csv` contains wave and repeated-family differences in listed task order.
- `planning.csv` covers 5, 10, 20 and 30 point targets. Trial counts cover two arms only.
