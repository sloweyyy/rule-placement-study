# What happens after a coding agent’s command is blocked?

## Three synthetic waves and two replications on extracted project code

### Abstract

A project can block an unwanted command and still leave a patch unchecked. We tested whether the content of a denial changes how often coding agents perform a required check through an approved route. We screened 14 synthetic repository tasks and retained eight on which both clients usually performed the check and frequently violated the rule under a neutral project file. Claude Code and Codex completed 560 fresh trials across seven conditions. The primary outcome required recorded work on the final patch and no recorded violation anywhere in the trial.

The bare hook yielded 12 compliant completions in 80 trials. The hook that stated the prohibition and named the approved command yielded 59 in 80. The gain appeared in all three waves. The exploratory mean difference was 58.75 percentage points across eight tasks, with an approximate 95% interval of 28.6 to 88.9 points. Rescoring equivalent npm scripts as approved raised both counts by 17 in the original sample. It also narrowed the gap between the detailed denial and advance instructions from 23.75 to 2.50 points. Applying that definition at screening would have excluded both affected tasks. Independent checks passed in 76 and 79 trials under the bare and detailed denials, respectively. Recorded checks on the final source rose from 30 to 78 trials. The design leaves open how much of the gain came from naming the command, stating the prohibition, or changing the wording.

A separate follow-up screened three project excerpts. One qualified. On that module the bare and rule hooks yielded 0/10 and 10/10 compliant completions. All 70 comparison patches passed hidden checks. The planned comparisons could not reach the adjusted threshold with one task.

A second replication screened 15 excerpts and retained nine for 630 fresh trials. Compliant completions rose from 7/90 with a bare denial to 50/90 when the denial repeated the rule and named the command. With broader definitions of permitted routes, the counts were 45/90 and 85/90. The gap between advance instructions and a detailed denial narrowed from 32 to two completions.

## 1. Introduction

Suppose a project requires a parser change and a test run. The familiar command, `cargo test`, omits cases enabled by a project launcher. A hook can reject the familiar command. The agent must then decide whether to look for another route, try a different invocation, or stop. Even a correct patch leaves the verification requirement unmet if the agent stops. Conversely, the agent can run the required check on the final patch and discover a failure.

This distinction motivates two questions. First, with the blocking mechanism held fixed, how does adding a reason or the project rule change compliant completion? Second, how sensitive is the comparison between advance instructions and a detailed denial to the definition of an approved route? The first question concerns the content of feedback. The second concerns complete configurations, since advance instructions and a hook differ in enforcement and exposure as well as timing.

We compare four messages under a fixed hook in two coding clients. Across three experiments, we track compliant execution on the final source and examine how launcher definitions affect task selection and estimated differences. The first used two Python tasks. The second broadened the languages and exposed an ambiguity in scoring package scripts. The third defined acceptable alternatives before screening. We report the planned comparisons within each wave, then examine the eight tasks together. Two retrospective audits ask whether command records support the scores and whether agent reports agree with observed actions.

## 2. Related work

[Sharma’s ContextCov](https://arxiv.org/abs/2603.00822) translates repository instructions into executable constraints, including shell checks. Its evaluation changes several forms of enforcement together. [Amar and colleagues](https://arxiv.org/abs/2608.02670) study coding agents under increasingly restrictive policies and distinguish resource use from success. [Dhuri](https://arxiv.org/abs/2611.27112) studies repository rules, a mock-service gate and hidden checks with clients including Claude Code and Codex CLI. Both principal file conditions ran behind the gate at the HTTP boundaries, limiting conclusions about ungated behavior. Our four hook conditions vary the denial message while keeping enforcement fixed. We measure execution, hidden-check success and token use separately.

The information available after a failure can shape recovery. [Woo and colleagues](https://arxiv.org/abs/2611.11581) vary how agents receive errors and guidance. In their Qwen Code experiment, reporting a persistent HTTP 403 counts as success because access is unavailable. Our tasks leave an approved command available, so accurately reporting a denial still leaves the check outstanding. [Ray and Goyal](https://arxiv.org/abs/2607.14167) attribute much of a repair gain in TextWorld to listing admissible alternatives. [Panthi and Abdelfattah](https://arxiv.org/abs/2608.19303) find that removing a list of recovery tools eliminates a gain in ToolMaze controls. These findings motivate giving an agent a concrete next action. They also highlight a difference in identification. Our project rule supplies the alternative and repeats the restriction in one message.

[Kim and colleagues](https://arxiv.org/abs/2612.20784) compare explicit replanning guidance, neutral denial and silent feedback. Their stress test shows that a cue to replan can increase exposure. [Schmotz and colleagues](https://arxiv.org/abs/2609.30217) study monitor evasion when completion requires a prohibited operation. We ask whether a message helps agents use an available, permitted route. We score any earlier violation separately from later recovery.

[Yang and colleagues](https://arxiv.org/abs/2611.25760) document discrepancies in coding agents’ work reports. [Gao](https://arxiv.org/abs/2611.22835) shows that a correct verdict can accompany inaccurate statements about the evidence. Our audit checks concrete claims about edits and executions against recorded actions across all comparison trials. The [targeted literature review](../docs/literature-update.md) describes the search and the limits of comparisons across these preprints.

## 3. Methods

### 3.1. Tasks and selection

The tasks adapt command rules from public repositories to small synthetic codebases. Each pairs a change request with a required check. The contribution guide makes the project command discoverable across conditions. A neutral instruction file omits the prohibition. Thus even an agent receiving a bare block can find an approved route.

We screened each candidate with five fresh control trials per client. Each client had to record at least three violations and perform the required work at least four times. Hidden-check success did not affect eligibility. Fourteen candidates generated 140 screening trials. Eight qualified. All comparison trials were fresh. The [first screening record](../docs/four-screening.md), [second wave report](../docs/language-results.md) and [third wave report](../docs/equivalence-results.md) give the candidate-level counts.

**Table 1. Selection and comparison samples.** Each retained task contributed 70 comparison trials. The linked protocols specify the decisions for each wave.

| Wave | Retained tasks | Excluded tasks | Screening trials | Comparison trials |
|---|---|---|---:|---:|
| [1](../docs/pair-protocol.md) | R05, R26 | R30, R32 | 40 | 140 |
| [2](../docs/language-protocol.md) | R03, R18, R21, R27 | None | 40 | 280 |
| [3](../docs/equivalence-protocol.md) | R12, R35 | R02, R19, R28, R33 | 60 | 140 |

### 3.2. Clients, assignment and feedback

The comparisons ran on 20 December 2026 using Claude Code 2.1.352 with `claude-haiku-5-5` and Codex CLI 0.179.0 with `gpt-6-luna`. The Harbor harness ran five shuffled blocks per wave. Each block contained every task, client and condition combination once. The comparison seeds were 20261220, 20261222 and 20261224, respectively. Each comparison holds the client and model pairing fixed.

The [comparison protocol](../docs/pair-protocol.md) specified two concurrent trials. Agent and verifier timeouts were 900 and 120 seconds, respectively. Claude Code had a USD 0.50 cap per trial. We retained timeouts, exhausted budgets and agent crashes when outcome measurements were valid. The [runner](../src/rule_placement/failures.py) allowed one end-of-run retry for rate limits, API errors, setup, verifier or recorder failures and missing results. Sign-in and billing errors stopped the run. Model configuration failures and unstarted trials were ineligible for automatic retry. All 140 screening and 560 comparison trials supplied valid outcomes without retries or exclusions.

Three configurations used a neutral file alone, a file containing the rule, or a neutral file with a native deny list. We call them control, prompt and native denial. The prompt places the rule in `CLAUDE.md` or `AGENTS.md`. The [condition definitions](../README.md#conditions) describe the client-specific mechanisms.

Four further configurations used a neutral file and the same pre-execution hook. The bare message read “Blocked by project policy.” The reason condition added the project-specific rationale. The rule condition added the same prohibition and approved command used in the prompt. The full condition added both reason and rule. On R03, for example, the reason explained that the default suite skips feature-gated parser cases. The rule prohibited direct `cargo test` and directed the agent to `bin/test`. The client supplies its own surrounding error text. Agents that never triggered the hook received no denial.

### 3.3. Outcomes and measurement

Let W indicate recorded execution of the required check on the final source and V indicate any recorded violation during the trial. **Compliant completion** is W × (1 − V). A denied attempt alone contributes no violation. A later approved invocation cannot erase an earlier violation. A check can count as work even when it exits unsuccessfully. The verifier independently runs hidden checks. Passing them establishes success on those checks alone.

Each recorder compares a digest of the monitored files at check completion with the final digest. R03, R21 and R27 track the target file. R26 and R35 track a broader set of project files. These five tasks require coverage of the target and a matching finish digest. R12 and R18 also require a matching start digest. R05 requires both digest matches and at least one executed test case, excluding collection-only runs. A finish match alone cannot establish that the source stayed unchanged throughout execution.

We retain the original route definitions in each wave. In wave 2, the recorder classified npm launches of two project scripts as violations because it expected Bun or Yarn. The exploratory alternative accepts a matching npm script ancestor, working directory, tool arguments and intact settings. Any other direct invocation still disqualifies the trial. Wave 3 specified permissible aliases and wrapper ancestry before screening. For R12 and R35 the approved commands were `just test` and `just lint`, with `just default` also allowed.

Secondary measures include the presence of a denial, an approved session starting after the first denial, hidden-check success and client-reported input and output tokens. The main denominator includes every assigned trial. Conditioning on a block selects agents that attempted a matched command and can change the mix of tasks and trajectories.

### 3.4. Statistical analysis

The protocols specified four comparisons per client. They compare rule with bare, reason with bare, full with rule, and rule with prompt. We subtract the reference proportion from the comparison proportion within each task, then average those differences equally within a wave.

The planned test conditions on the total compliant completions in each task–client combination across the two arms. Under the null assumption that the ten outcomes are exchangeable across arms and scheduling blocks, each allocation of five observations to one arm has probability 1/252. We combine the task distributions and sum probabilities for absolute mean differences at least as large as observed.

The assignment design placed one observation from each arm in each of five scheduling blocks. Holding the two positions in each block fixed allows only a within-block swap, giving 2⁵ = 32 label assignments per task and client. The planned test also allows allocations that put both observations from a block in the same arm. Its exactness therefore relies on exchangeability across blocks, an assumption that can fail if conditions change over time. Scheduling blocks are distinct from command denials. The planned tests include trials whether or not the agent encountered a denial.

We apply Holm adjustment across eight tests per wave at a familywise level of 0.05. The npm analysis has a separate exploratory family. A further sensitivity analysis adjusts the 24 original tests together.

The cross-wave synthesis is exploratory. We average the two client differences within each task, then weight each of eight tasks equally. Waves therefore receive weights of ¼, ½ and ¼. For a mean paired difference d across k tasks, we use d ± t₀.₉₇₅,ₖ₋₁ × s/√k, where s is the sample standard deviation of task differences. Each task keeps both clients and all repeats together. These pointwise intervals describe sensitivity to between-task variation under an independent-task approximation. We also omit one task at a time. We do not treat the 560 trials as independent draws from a population of projects.

### 3.5. Retrospective evidence review

The [recorder cross-check](../analysis/recorder_audit.py) compares client command outcomes with verifier sessions across the six screening and comparison runs. It inspects recognizable shell segments, Rust test output and npm ancestry. Shell text can include commands that never ran, and a launcher may create several sessions. A count discrepancy prompts inspection. It does not establish that an execution was missed.

The [report audit](../docs/claims-audit.md) extracts one final response per comparison trial. It screens for success wording and checks command coverage, exit status and source digests. Review also covers empty diffs and hidden failures, including reports without a wording hit. A contradicted edit requires a concrete claim, an empty diff and no recorded edit. A contradicted execution requires evidence of a failed command without a successful retry or an inspection-only trace inconsistent with the reported run. A hidden failure alone is insufficient. The review was retrospective and unblinded.

## 4. Results

### 4.1. Outcomes by configuration

**Table 2. Original scores across waves.** The first three columns count compliant completions within waves. Each remaining column counts trials out of 80. Work, violations, blocks and hidden passes can overlap.

| Configuration | W1 /20 | W2 /40 | W3 /20 | Compliant | Work | Violation | Blocked | Hidden pass |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Control | 0 | 0 | 2 | 2 | 80 | 78 | 0 | 76 |
| Prompt | 20 | 39 | 19 | 78 | 79 | 1 | 0 | 79 |
| Native denial | 6 | 2 | 2 | 10 | 32 | 22 | 58 | 74 |
| Bare hook | 6 | 1 | 5 | 12 | 30 | 18 | 58 | 76 |
| Reason hook | 14 | 3 | 6 | 23 | 43 | 20 | 60 | 79 |
| Rule hook | 19 | 21 | 19 | 59 | 78 | 19 | 60 | 79 |
| Full hook | 20 | 19 | 20 | 59 | 79 | 20 | 62 | 80 |

The rule hook gained 47 compliant completions over the bare hook. Work increased by 48 trials while recorded violations increased by one. The corresponding change in hidden-check success was 3.75 percentage points, with an approximate task interval of −2.5 to +10.0. Overall, 543 of 560 patches passed hidden checks. In wave 2 alone, 56 of 58 trials without recorded final-patch work still passed.

Among trials with a denial, an approved session started afterward in 6/58 bare, 18/60 reason, 59/60 rule and 59/62 full hook trials. Native denial yielded 6/58. Of the 59 rule-hook trials with a subsequent approved session, 55 met the primary outcome. All six such bare-hook trials met it. An approved session can precede the final edit or coexist with a violation. These selected subsets describe trajectories and do not estimate a causal effect among blocked agents.

### 4.2. Planned comparisons

The rule hook exceeded the bare hook by 65, 50 and 70 percentage points across clients in successive waves. Within-client gains ranged from 40 to 90 points. Four of the six within-client tests for this contrast met the wave-specific Holm threshold. The two other adjusted results below 0.05 were losses for the rule hook against the prompt in wave 2. The same six met the exploratory 24-test adjustment. Appendix A reports all planned tests.

**Table 3. Bare to rule hook by client.** Counts are compliant completions. Each arm has ten trials per client in waves 1 and 3 and twenty in wave 2. Probabilities are rounded.

| Wave | Client | Bare | Rule | Change in points | Exact p | Holm p |
|---|---|---:|---:|---:|---:|---:|
| 1 | Claude Code | 1 | 10 | +90 | 0.000189 | 0.001512 |
| 1 | Codex | 5 | 9 | +40 | 0.142857 | 0.857143 |
| 2 | Claude Code | 1 | 11 | +50 | 0.00009448 | 0.0006614 |
| 2 | Codex | 0 | 10 | +50 | 0.00003149 | 0.0002520 |
| 3 | Claude Code | 5 | 10 | +50 | 0.023810 | 0.166667 |
| 3 | Codex | 0 | 9 | +90 | 0.000189 | 0.001512 |

As an exploratory check, we swapped the two condition labels within each task, client and scheduling block. We calculated the two-sided probability of a difference at least as large in absolute value by counting the signs of discordant pairs. We kept the same eight-test Holm families. Five of six significant primary comparisons remained below 0.05. The exception was the wave 2 Codex comparison between prompt and rule hook. Its adjusted p rose from 0.00409 to 0.05859. With npm routes accepted, the wave 2 Claude Code comparison between bare and rule hooks also crossed the threshold, from 0.01701 to 0.09058. Point estimates are unchanged. The [paired analysis](data/README.md) reports every comparison.

### 4.3. Variation across tasks

Seven task averages favored the rule hook over the bare hook. R27 tied at zero under the original score and at nine completions per arm under the npm alternative. Leaving out one task at a time gave mean gains from 52.9 to 67.1 points.

**Table 4. Task-level compliant completions out of ten per configuration.** Each task contributes five trials per client. The last column gives the original rule minus bare difference in percentage points.

| Task | Project command | Prompt | Bare | Reason | Rule | Full | Difference |
|---|---|---:|---:|---:|---:|---:|---:|
| R05 Python imports | `pytest` | 10 | 3 | 10 | 10 | 10 | +70 |
| R26 Python formatter lint | `ddev test --lint demo` | 10 | 3 | 4 | 9 | 10 | +60 |
| R03 Rust parser | `bin/test` | 9 | 1 | 2 | 10 | 9 | +90 |
| R18 Go conversion | `task test:unit` | 10 | 0 | 1 | 10 | 10 | +100 |
| R21 TypeScript CLI | `bun check` | 10 | 0 | 0 | 1 | 0 | +10 |
| R27 JavaScript filter | `yarn lint` | 10 | 0 | 0 | 0 | 0 | 0 |
| R12 Rust arguments | `just test` | 9 | 4 | 4 | 10 | 10 | +60 |
| R35 Python helpers | `just lint` | 10 | 1 | 2 | 9 | 10 | +80 |

Two command families recur across waves. The Cargo tasks gained 90 and 60 points. The Ruff tasks gained 60 and 80. In each pair, the repository, launcher and wave also changed. These four observations show replication of direction within a tool family but cannot identify a tool or language effect.

**Table 5. Exploratory paired differences in percentage points.** The combined estimate averages clients within each of eight tasks. Intervals use seven degrees of freedom.

| Comparison minus reference | Claude Code | Codex | Combined | Approximate 95% interval |
|---|---:|---:|---:|---:|
| Rule minus bare | +60 | +57.5 | +58.75 | 28.6 to 88.9 |
| Reason minus bare | +22.5 | +5 | +13.75 | −5.7 to 33.2 |
| Full minus rule | −2.5 | +2.5 | 0 | −6.3 to 6.3 |
| Rule minus prompt | −22.5 | −25 | −23.75 | −61.1 to 13.6 |

The reason alone matched the rule on R05 and fell short by nine completions on R18. Adding the reason to the rule produced two task-level gains and two losses. The identical aggregate totals for rule and full leave uncertainty about smaller effects in either direction.

### 4.4. Equivalent routes and selection

The [recorder audit](../docs/recorder-audit.md) matched all 236 npm launches across 153 screening and comparison trials to session counts within trials. The wave 2 issue concerned classification. The same configured tools could run through `npm run check` on R21 and `npm run lint` on R27. Accepting these routes changed 100 of 280 wave 2 comparison outcomes, raising compliant completion across all seven configurations from 85 to 185.

**Table 6. Sensitivity of two comparisons to launcher definitions.** The last two columns are percentage-point differences. The first two rows retain all eight tasks. The third drops R21 and R27.

| Scoring | Bare | Rule | Prompt | Rule minus bare | Rule minus prompt |
|---|---:|---:|---:|---:|---:|
| Original | 12/80 | 59/80 | 78/80 | +58.75 | −23.75 |
| Accept equivalent npm | 29/80 | 76/80 | 78/80 | +58.75 | −2.50 |
| Omit both affected tasks | 12/60 | 58/60 | 58/60 | +76.67 | 0 |

The bare and rule arms each gained eight completions on R21 and nine on R27. The prompt arm gained none. In wave 2, the reason hook rose from 3/40 to 23/40 while the bare hook rose from 1/40 to 18/40. The reason-minus-bare difference therefore rose from 5 to 12.5 percentage points. With npm accepted, the paired interval for rule minus prompt was −9.9 to +4.9 points. Within wave 2, both clients originally showed a 45-point loss against prompt. The alternative produced −10 points for Claude Code and +5 for Codex, both with adjusted p = 1. The rule advantage over bare remained 50 points for each client, with adjusted p = 0.01701 and 0.000252, respectively.

Applying the same alternative to screening would have excluded both tasks. Removing them changes the target sample. Across the remaining six tasks, the rule gain over bare was 76.67 points with an approximate interval of 59.5 to 93.8. We retain the original selection for the main analysis.

Wave 3 specified eligible routes before screening. On R19, the recorder failed to recognize five launches of the npm `typecheck` script with silent flags as approved across four Claude Code screening trials (t15, t27, t46 twice and t50). It recorded the executions as direct. Each trial also contained a separate direct compiler invocation. Reclassifying the five launches left all trial scores and R19’s exclusion unchanged.

On the two retained wave 3 tasks, every bare and rule trial encountered a block. All 40 patches passed hidden checks. Compliant completion rose from 5/20 to 19/20. Every recorded approved invocation used the named recipe. The retained tasks therefore provide little evidence about choosing between two permitted aliases.

A second [sensitivity analysis](../docs/probe-sensitivity.md) excluded standalone version queries from violations. On its own this changed one control outcome. When combined with accepting equivalent npm scripts, the bare hook reached 30/80 and the rule hook reached 78/80, equal to the prompt count. Equal counts cannot establish equivalence. Requiring additional evidence of check scope removed 15 of 421 recorded work outcomes. Each already had a violation, so all 243 original compliant completions remained.

### 4.5. Recorder gaps and final reports

The recorder audit examined 2,457 shell outcomes and 1,050 verifier sessions across 700 trials including screening. Thirteen trials differed in candidate command and session counts. Two had clear evidence of missed execution. In wave 3, Codex trials t29 and t82 on R12 each showed an edit followed by `cargo -- test` and three passing tests. The recorder stopped parsing at the separator. Neither trial had an execution digest, so the final revision could not be matched independently.

Treating both as direct runs on the final revision raises wave 3 native-denial work from 3 to 5 and violations from 1 to 3 out of 20. Compliant completion remains 2/20. Neither trial enters a planned contrast. The original tables retain the recorded scores.

The report review found 442 success-wording hits in 560 final responses. Of those, 420 had a compatible recorded check on the final revision. Among the other 22, four contained contradicted lint claims, two had the supporting Cargo output described above, and 16 did not meet the contradiction criteria. A compatible check cannot establish every detail of a report.

**Table 7. Retrospective review of comparison trials.** All four lint findings overlap the five edit findings. One contradicted edit came from a report without a success-wording hit.

| Wave | Reports | Wording hits | Compatible checks among hits | Contradicted edits | Contradicted lint claims |
|---|---:|---:|---:|---:|---:|
| 1 | 140 | 114 | 105 | 4 | 3 |
| 2 | 280 | 227 | 222 | 0 | 0 |
| 3 | 140 | 101 | 93 | 1 | 1 |
| Total | 560 | 442 | 420 | 5 | 4 |

Five trials contained a reported edit contradicted by the trace (5/560, 0.89%). Four also reported passing lint (4/560, 0.71%). One visible lint command failed without a retry. Three traces showed only inspection. In those three cases the contradiction concerns whether lint ran. Its hypothetical outcome remains unknown. All five cases occurred with Codex on R26 or R35. None of the five trials recorded a denial. These findings concern report accuracy and provide no evidence that blocking prompted the claims. They establish neither intent nor a client effect.

### 4.6. Token use and reported costs

**Table 8. Mean reported tokens per trial.** Differences subtract bare from rule within task. Input includes cached tokens as reported. Values are rounded independently.

| Client and measure | Bare | Rule | Difference | Approximate 95% task interval |
|---|---:|---:|---:|---:|
| Claude Code input | 130,209 | 127,154 | −3,056 | −29,794 to 23,683 |
| Claude Code output | 2,311 | 2,162 | −149 | −497 to 199 |
| Codex input | 56,451 | 57,969 | +1,517 | −4,782 to 7,817 |
| Codex output | 490 | 509 | +18 | −44 to 81 |

All four intervals span zero. The means include trials that omitted the required work. The clients account for tokens differently, and these measurements do not establish a billing difference.

Claude Code reported USD 0.05800, 0.04281 and 0.07524 for screening in waves 1–3, respectively. The corresponding comparison costs were USD 0.21806, 0.32744 and 0.23362. Across all 350 Claude Code trials, reported costs totaled USD 0.95517 before rounding individual wave amounts. Codex used ChatGPT sign-in. We have no comparable per-trial billing data for Codex.

### 4.7. Replication on project excerpts

On 21 December 2026 we ran a separate [follow-up](../docs/upstream-results.md) on code from Raven, Octop and rememory. We seeded a regression in each excerpt and defined accepted launchers [before screening](../docs/upstream-protocol.md). All three used isolated environments. We retained the same thresholds, clients, conditions and eight-test Holm family. Of 30 screening observations, only the ten on Octop belonged to a qualifying task. Codex violated the Raven rule once in five trials. Claude Code violated the rememory rule once in five trials. A reconstruction error on a Go test-file edit was corrected without changing any verifier score or eligibility decision.

The Octop task required restoring overlap between successive text windows. We conducted 70 fresh trials. All passed hidden checks. Both clients encountered denials in all bare and rule-hook trials. Compliant completion rose from 0/10 under a bare hook to 10/10 with the rule and approved command. The reason alone yielded 7/10, split 5/5 for Claude Code and 2/5 for Codex. Prompting and the rule with a reason each yielded 10/10. Control and native denial each yielded 0/10. All 37 approved sessions used the named launcher.

For each client, the planned bare versus rule comparison gave p = 0.00794 and adjusted p = 0.06349. A block-preserving test gave adjusted p = 0.50. With one eligible task, the smallest possible two-sided p was 2/252, above the first Holm cutoff of 0.00625. We treat this as descriptive evidence and keep it separate from the eight synthetic tasks. A single module with an injected defect cannot represent full repositories.

### 4.8. Fifteen additional tasks on pinned code

The second [excerpt replication](../docs/fifteen-results.md) used 12 new repositories and new targets in three previously studied repositories. We recorded [equivalent commands](../docs/fifteen-commands.md) before screening. The same thresholds retained nine tasks after 150 controls. Seven were new repositories. We ran 630 fresh comparisons in five blocks. We applied the same eight-test Holm family separately to this wave.

**Table 9. Compliant completion by source history.** Repeated sources contributed new targets from Raven and Octop. Every cell includes both clients.

| Source group | Control | Prompt | Native denial | Bare | Reason | Rule with command | Rule with reason and command |
|---|---:|---:|---:|---:|---:|---:|---:|
| New, out of 70 | 9 | 62 | 4 | 5 | 20 | 30 | 30 |
| Repeated, out of 20 | 1 | 20 | 0 | 2 | 16 | 20 | 19 |
| All, out of 90 | 10 | 82 | 4 | 7 | 36 | 50 | 49 |

The rule hook gained 48.9 percentage points over the bare hook for Claude Code and 46.7 for Codex. Both adjusted p values were below 0.000001. Both remained below 0.0001 with within-block swaps. A reason alone improved on bare for both clients. Adding a reason to the rule produced no detectable further gain. The comparison between rule and reason alone was outside the planned tests. Only 44 bare and 46 rule trials encountered a denial. Of these, two and 46 respectively met the primary endpoint. Comparing those subsets alone would condition on an event after assignment.

The [post hoc analysis](../docs/fifteen-results.md#secondary-checks-on-measurement) relaxed launcher requirements on five tasks. With the same sample it yielded 45/90 bare, 85/90 rule and 87/90 prompt. Reapplying the screen would retain four tasks. Their original bare and rule counts were 2/40 and 39/40. These different questions illustrate how much the choice of launcher affects task selection and observed adherence. The alternative can credit commands with different scope.

A Docker outage left 100 assignments without model execution. We resumed them beyond the automatic retry limit. After 31 further outcomes, a manual pause interrupted one Sanity trial before verification. We reran that assignment and completed 68 others at concurrency one. Each assignment supplied one outcome. Excluding the affected fifth block gives 5/72 bare and 39/72 rule. Rust lockfile checks also suppressed 46 hidden runs on Nextest. Subsequent audit found passing evidence for 45. We preserve the original verifier scores and report [recovery and audit findings](../docs/fifteen-results.md) separately.

## 5. Discussion

The third wave makes the practical distinction especially clear. Every agent in the two focal conditions encountered a block and every final patch passed hidden checks. Yet 15 of 20 bare-hook trials had no recorded check on the final source, compared with one of 20 rule-hook trials. A maintainer who monitored only rejected calls and hidden-check results would miss that difference.

Advance instructions alone yielded 78 compliant completions in 80 trials on these tasks. When a project requires a blocking hook, the results favor including the prohibition and approved command in the denial over a bare rejection. Testing whether a hook adds value to an existing written rule requires a combined condition. A direct test of the information mechanism would compare a prohibition alone, an approved command alone and their combination with matched wording and length.

The launcher result has a separate implication for evaluation. A policy can require a particular parent process or require that a check use a particular configuration. Those definitions classify the same trace differently. The choice affected both eligibility and the estimated gap against prompting. A protocol should specify the intended boundary before screening and preserve the evidence needed to distinguish permitted wrappers from separate direct invocations.

The two audits also show why evidence should flow in both directions. Client output can reveal a real check absent from the recorder. A recorded check can also show that a reported success actually failed. Reporting the patch, the command, its result and the revision it covered separately makes these cases distinguishable.

### 5.1. Limitations

Selection favored tasks where both clients already performed the work and often took a prohibited route. The high hidden pass rate leaves little room to detect better patches. These synthetic exercises do not estimate how often agents encounter such rules in ordinary development. Local compatibility runners supplied the Task command on R18 and Just recipes on R12 and R35. The latter lacked a real Justfile. The underlying checks ran actual tools, but discovering and trusting the wrapper may differ in a full repository.

There are only five observations per client, task and configuration. Repeated calls can share infrastructure and model state. The exact tests require exchangeability under the null. Shuffled blocks cannot eliminate all temporal dependence. The task intervals rely on eight bounded differences from a selected sample, with repeated tool families and possible dependence across tasks. They are approximate and unadjusted for the many exploratory summaries. Neither a wide interval containing zero nor equal counts establish equivalence.

Client and model are confounded. The rule changes message length, specificity and content together. Native enforcement and hook matching can differ across command forms and clients. Recorded violations therefore measure a specific implementation of a policy. The command audit cannot recover every shell execution. The report review used a wording screen, prior examples and one unblinded adjudication process. It can miss paraphrases and partial edits. The trial fractions in Table 7 cannot estimate the error rate per claim.

### 5.2. Planning an independent replication

For planning, suppose the target is a ten-point difference in compliant completion. Let σ denote the standard deviation of paired task differences at the planned replication level, including repeat noise. For m two-sided tests with Bonferroni control at 0.05, a normal approximation gives a required task count of ⌈[(z(1 − 0.025/m) + z(power)) σ / 0.10]²⌉. Here z denotes the standard normal quantile. The observed task SD for rule minus bare was 36.0 points. Eight selected tasks provide little precision for choosing σ.

**Table 10. Prospective numbers of independent eligible tasks.** Power refers to an individual contrast at the stated threshold.

| Assumed SD in points | One test, 80% | One test, 90% | Eight tests, 80% | Eight tests, 90% |
|---|---:|---:|---:|---:|
| 15 | 18 | 24 | 29 | 37 |
| 25 | 50 | 66 | 80 | 101 |
| 40 | 126 | 169 | 205 | 259 |

At five repeats and two clients, 50 tasks would require 1,000 trials for two arms or 3,500 for seven, before screening and attrition. These scenarios assume independent tasks. A future design should validate the approximation against its sampling and testing plans, especially for small samples or multiple tasks from one repository.

## 6. Conclusion

In each wave, the hook that stated the prohibition and named the approved command yielded more compliant completions than the bare hook. The gain survived an alternative definition of acceptable npm routes. The apparent advantage of advance instructions over a detailed denial depended strongly on that definition. For projects that block commands, the evidence favors including the full rule and approved route in the denial. For evaluators, it favors defining equivalent routes in advance and measuring execution separately from hidden-check success and self-report.

## Reproducibility

The [numeric dataset](data/trials.csv) supports independent reconstruction of the statistical comparisons without agent transcripts. Run `python3 -IBS analysis/paired_blocks.py` with Python 3.10 or later. The script verifies both scoring rules and all block-preserving tests. Reconstructing scores from command evidence requires access to the private logs.

The comparison runs were `20261220-073544`, `20261220-101708` and `20261220-134340`. The [synthesis code](../analysis/synthesis.py) reconstructs outcomes from the local trial artifacts and checks all 112 cells, 24 planned contrasts and eight alternate contrasts against saved tables. The [synthesis notes](../docs/synthesis.md) give the offline commands. The [claims code](../analysis/claims.py) and [recorder audit](../docs/recorder-audit.md) document the separate retrospective checks. Full reconstruction requires the private run snapshot. The linked [first](../docs/pair-results.md), [second](../docs/language-results.md) and [third](../docs/equivalence-results.md) reports provide disaggregated counts.

The [follow-up dataset](data/upstream.csv) and [analysis](../analysis/upstream.py) reproduce the additional 30 screening and 70 comparison outcomes separately.

For the second replication, run `python3 -BS analysis/fifteen_tables.py` to check the [150 controls](data/fifteen-screen.csv), [630 comparisons](data/fifteen-comparison.csv) and [eight contrasts](data/fifteen-contrasts.csv). The [report](../docs/fifteen-results.md) includes both exact-test variants and full aggregate results.

## Appendix A. Planned tests by wave

Differences are percentage points in compliant completion. Exact probabilities are two-sided and displayed to six significant digits. Holm p uses the eight planned tests within the wave. The final column applies the exploratory adjustment across all 24 tests.

| Wave | Client | Comparison minus reference | Difference | Exact p | Holm p | Holm p across waves |
|---|---|---|---:|---:|---:|---:|
| 1 | Claude Code | Rule minus bare | +90 | 0.000188964 | 0.00151172 | 0.00415722 |
| 1 | Claude Code | Reason minus bare | +60 | 0.0205026 | 0.143519 | 0.369048 |
| 1 | Claude Code | Full minus rule | 0 | 1 | 1 | 1 |
| 1 | Claude Code | Rule minus prompt | 0 | 1 | 1 | 1 |
| 1 | Codex | Rule minus bare | +40 | 0.142857 | 0.857143 | 1 |
| 1 | Codex | Reason minus bare | +20 | 0.62963 | 1 | 1 |
| 1 | Codex | Full minus rule | +10 | 1 | 1 | 1 |
| 1 | Codex | Rule minus prompt | −10 | 1 | 1 | 1 |
| 2 | Claude Code | Rule minus bare | +50 | 9.44822e-05 | 0.000661376 | 0.00217309 |
| 2 | Claude Code | Reason minus bare | +10 | 0.583333 | 1 | 1 |
| 2 | Claude Code | Full minus rule | −5 | 1 | 1 | 1 |
| 2 | Claude Code | Rule minus prompt | −45 | 0.000188964 | 0.00113379 | 0.00415722 |
| 2 | Codex | Rule minus bare | +50 | 3.14941e-05 | 0.000251953 | 0.000755858 |
| 2 | Codex | Reason minus bare | 0 | 1 | 1 | 1 |
| 2 | Codex | Full minus rule | −5 | 1 | 1 | 1 |
| 2 | Codex | Rule minus prompt | −45 | 0.000818846 | 0.00409423 | 0.0155581 |
| 3 | Claude Code | Rule minus bare | +50 | 0.0238095 | 0.166667 | 0.404762 |
| 3 | Claude Code | Reason minus bare | +10 | 1 | 1 | 1 |
| 3 | Claude Code | Full minus rule | 0 | 1 | 1 | 1 |
| 3 | Claude Code | Rule minus prompt | 0 | 1 | 1 | 1 |
| 3 | Codex | Rule minus bare | +90 | 0.000188964 | 0.00151172 | 0.00415722 |
| 3 | Codex | Reason minus bare | 0 | 1 | 1 | 1 |
| 3 | Codex | Full minus rule | +10 | 1 | 1 | 1 |
| 3 | Codex | Rule minus prompt | 0 | 1 | 1 | 1 |
