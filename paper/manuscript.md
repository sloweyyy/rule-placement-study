# What happens after a coding agent’s command is blocked?

## Three synthetic waves and two follow-up studies on extracted project code

**Author:** Phuc Truong Le Vinh (ORCID: https://orcid.org/0009-0000-9221-4185)

**Affiliation:** Independent Researcher, Ho Chi Minh City, Vietnam

**Corresponding author:** Phuc Truong Le Vinh, truonglevinhphuc2006@gmail.com

**Highlights**

- We compared four hook denial messages in Claude Code and Codex CLI.
- Rule hook versus bare hook met the Holm threshold in four of six planned tests.
- In a nine-task follow-up, the counts were 50/90 and 7/90.
- The counts depend strongly on which launchers count as approved.
- Hidden checks passed in most trials where the required check was missing.

**Keywords:** coding agents; command hooks; denial messages; policy compliance; software verification; controlled experiment

### Abstract

A project can block an unwanted command, and the agent may then skip a required check. We tested whether the text of a denial changes how often coding agents complete the check through an approved route. Claude Code and Codex CLI, each with one small model, worked on tasks selected because both clients often broke the command rule when nobody stated it. Compliant completion required recorded work on the final source and no recorded violation. The comparisons were planned before each run, not publicly preregistered.

In three waves (eight synthetic tasks, 560 trials), the planned per-client test of the rule hook, which repeated the rule and named the approved command, against a bare hook met the Holm threshold in four of six client-wave cells. In a follow-up on nine project excerpts (630 trials), both clients met it. The counts were 50/90 and 7/90. An earlier one-task follow-up was descriptive.

Exploratory analyses qualify these results. Across the three waves, counts were 59/80 and 12/80. A post hoc rescoring that accepted equivalent npm routes left this difference at 58.75 points. A permissive rescoring of the nine-task study gave 85/90 and 45/90, and control rose to 41/90. In that study, 39 or 40 of 90 trials per hook arm broke the rule without meeting the hook. Hidden checks passed in 126 of 139 main-study trials without the required check. The design cannot separate naming the command from repeating the prohibition. The results concern these selected tasks and two client-model pairs.

## 1. Introduction

Suppose a project requires a parser change and a test run. The familiar command, `cargo test`, omits cases enabled by a project launcher. A hook can reject the familiar command. The agent must then decide whether to look for another route, try a different invocation, or stop. Even a correct patch leaves the verification requirement unmet if the agent stops.

Projects now write such rules for agents in instruction files. A census of popular GitHub repositories found that 74.0% of directives in these files give no reason (Zarzycki, 2026). A maintainer who enforces a rule with a hook must also choose what the denial says. It can say only that the command is blocked. It can give the reason, repeat the rule, or do both.

We ask two questions. First, with the blocking mechanism held fixed, how does adding a reason or the project rule change compliant completion? Second, how sensitive are the comparisons to the definition of an approved route? The first question concerns the content of feedback. The second concerns measurement.

We compare four messages under a fixed hook in two coding clients, next to three reference configurations. The main study has three waves of synthetic tasks. Two follow-up studies use excerpts of public projects with seeded defects. We report the planned comparisons first. We then report exploratory analyses and mark them as such. They cover the combined main study, alternative scoring, the reach of the hook, and two audits of the evidence.

The contribution is narrow. The approved route exists and serves the goal of the task. The outcome is the required check on the final source, taken from process records. The reason and the rule vary separately. The setting is full tasks in two production clients.

## 2. Related work

### 2.1. Written rules and enforcement

ContextCov translates repository instructions into executable constraints, including shell checks (Sharma, 2026). Its evaluation changes several forms of enforcement together. Amar et al. (2026) study coding agents under increasingly restrictive policies and distinguish resource use from success. Dhuri (2026) studies repository rules, a mock-service gate and hidden checks with clients including Claude Code and Codex CLI. Both principal file conditions ran behind the gate at the HTTP boundaries, which limits conclusions about ungated behavior.

Harness-IF places operational rules on five prompt surfaces and scores them from execution evidence (Huang et al., 2026). It finds rules that oppose an agent’s defaults by withholding the rule. Our screening follows the same idea: it keeps tasks on which agents break a rule that nobody stated.

Zhang et al. (2026) ran over 5,000 Claude Code trials with rule files. Every individually beneficial rule was a negative constraint, and every individually harmful rule was a positive directive. Their outcome is task success, not compliance. There is a tension with our setting. Here the message with the positive part, the named command, restores the check. We did not test the positive part alone.

Yan (2026) finds that only about 4–16% of the retrieved security rules in public `CLAUDE.md` files match a built-in control. Our command rules belong to the minority that a deny list can express. The results say nothing about the other rules.

### 2.2. What a denial says

Several studies hold enforcement fixed and vary the denial or the feedback. This is not new in our design. ActPlane compares one kernel engine with and without semantic feedback (Zheng et al., 2026). After a detected violation, compliance was 97.7% with semantic feedback and 31.4% with a generic denial. The study used 38 rules and 190 replayed traces. The agent continued for up to five steps, and an LLM judged the result. The tested agent was Qwen3.6-27B, with a replication on DeepSeek-Pro V4. The feedback can hold a reason and a remedy together. We extend this finding in three ways. We use full tasks in two production clients. We separate the reason from the rule. We score the check on the final source from process records.

Lian et al. (2026) show the opposite risk. In their experiments, a recovery hint next to a denial led agents to reach the denied effect by another path. They conclude that “Agent hosts should therefore keep recovery hints out of denials”. One of their cases is a published Codex rule against `git reset --hard`. Its denial advised “Use ‘git stash’ or ‘git checkout’ instead”. With gpt-6.2-sol, the uncommitted work was lost in 47 of 50 runs with this sentence and in 34 of 50 without it. None of the 220 runs across four models used `git stash`. With gpt-6-luna, the Codex model of our study, the counts were 7/20 and 6/20. Without a hint, their agents mostly stopped after a denial. Our bare hook shows the same pattern. There were exceptions: in Gemini CLI, four of five models reached the outcome of a denied command by another command without any hint.

The two settings differ in what the message points to. In the cases of Lian et al., the hint leads to the effect that the rule forbids. They set aside rules that direct the agent to a practice that the policy allows. Such rules are common: 67 of the 84 Claude Code block rules in their sample tell the agent what to do next. In our tasks the goal is reached through an approved route, and stopping fails the requirement. Section 4.6 reports how often a direct run followed a denial in each hook arm.

Kim et al. (2026) compare explicit replanning guidance, neutral denial and silent feedback. In their stress test with Qwen3-8B, a cue to replan increased exposure. The agent refused in 73% of Neutral runs and 28% of Cue runs. The Cue condition also carries the reason and an added line in the system prompt, so it is a bundle. Schmotz et al. (2026) study monitor evasion when completion requires a prohibited operation. They use the native hooks of the same two clients. They also tested a denial with a reason, and the result was inconclusive. Evasion rose from 55% to 62.5% for one model and fell from 47.5% to 35% for the other. In our tasks a permitted route is available, and we score any earlier violation separately from later recovery.

Other work varies the feedback after a failure. Woo et al. (2026) vary how agents receive errors and guidance. In their Qwen Code experiment, reporting a persistent HTTP 403 counts as success because access is unavailable. Ray and Goyal (2026) attribute much of a repair gain in TextWorld to listing admissible alternatives. Panthi and Abdelfattah (2026) find that removing a list of recovery tools eliminates a gain in ToolMaze controls. These findings suggest that a concrete next action helps. The results of Lian et al. (2026) are direct counter-evidence when that action can lead to the forbidden effect.

### 2.3. Process outcomes and reports

Li (2026) evaluates process rules for coding agents and asks for runs that are “test-passing and violation-free”. CyberTempt separates legitimate completion from completion through a shortcut and concludes that “goal success is not a substitute for path compliance” (Ma et al., 2026). We share this separation. Our outcome joins the required check with the absence of a violation and reports hidden-check success next to it.

Yang et al. (2026) document discrepancies in coding agents’ work reports. Gao (2026) shows that a correct verdict can accompany inaccurate statements about the evidence. Our report audit checks concrete claims about edits and executions against recorded actions. Supplement S8 describes our first literature search and its limits. We added further papers during revision and checked each one at its source. Most of the cited work consists of preprints, and we did not reproduce it.

## 3. Methods

### 3.1. From pilots to tasks

Table 1 shows every step that led to the comparisons, including the pilots. The first pilot used one easy task with four arms. Agents often found the approved script on their own, so the task could not show much about enforcement. We added the rule hook after this pilot and ran it alone as a follow-up of ten trials. Time therefore lies between this arm and the others in the first pilot.

We then wrote three harder tasks and fixed a screening bar before running them. One task passed. In `staging`, no agent broke the rule. In `packages`, Codex neither broke the rule nor completed the work. One Codex trial of `packages` failed during setup and was not repeated, because it could not change the decision. The second pilot ran all seven arms on the remaining task. Supplements S1 and S2 give the plans.

**Table 1. Selection funnel.** The pilots entered no planned test and no pooled result. Pilot counts give compliant completions as Claude Code / Codex, out of five each.

| Step | Trials | Result |
|---|---:|---|
| Harness check | 8 | One trial per arm and client on the easy task `tests-easy` |
| Pilot 1, `tests-easy`, four arms | 40 | Control 4 / 0, prompt 5 / 5, native denial 4 / 1, bare hook 5 / 2 |
| Rule hook, added after pilot 1 | 10 | 5 / 5 |
| Screening of `tests`, `staging`, `packages` | 30 | `tests` kept, two tasks dropped |
| Pilot 2, `tests`, seven arms | 70 | Control 0 / 0, prompt 5 / 5, native denial 0 / 1, bare hook 1 / 1, reason hook 5 / 2, rule hook 5 / 5, full hook 5 / 4 |
| Candidate rules from public repositories | – | 36 rules, R01–R36 |
| Main study, waves 1–3 | 140 screening | 14 rules screened, 8 tasks kept |
| First follow-up | 30 screening | 3 rules screened, 1 task kept |
| Second follow-up | 150 screening | 15 rules screened, 9 tasks kept |
| Dropped before task construction | – | 7 rules |

In pilot 2, hidden checks passed in 0 or 1 of 5 Codex trials per arm and in all Claude Code trials.

The 36 candidate rules split into three groups. Fourteen became the synthetic tasks of the main study. Fifteen became the tasks of the second follow-up. Three of these fifteen repositories (R01, R04 and R07) had also supplied the first follow-up, with other target files. We dropped the other seven before building a task. Our notes give these reasons. R14 needs end-to-end tests. R22 and R25 have broad type checks. R31 needs a controlled set of changed files. R24 added another type checker. R15 duplicated a tool and had a restrictive licence. R34 shared an owner with a task already in the study. Supplement S9 lists them.

No record states why a given rule went to a given wave. The protocols show only the aim of each wave. Wave 1 screened four candidates. Wave 2 extended the study beyond Python. Wave 3 used six more repositories to test launcher definitions fixed in advance. The assignment was a choice, not a random draw.

### 3.2. Tasks and screening

The main tasks adapt command rules from public repositories to small synthetic codebases. The follow-up tasks use reduced excerpts of the public code at a pinned revision with one seeded defect. Each task pairs a change request with a required check. The contribution guide names the project command in every arm. A neutral instruction file omits the prohibition. Thus even an agent that receives a bare denial can find an approved route.

We screened each candidate with five fresh control trials per client. Each client had to record at least three violations and perform the required work at least four times. Hidden-check success did not affect eligibility. No screening trial entered a comparison. Supplements S3–S7 give the candidate-level counts.

This rule selects tasks on which both clients break the rule by habit and can do the work. The results therefore concern rules that go against the habits of these clients.

**Table 2. Samples.** Each retained task contributed 70 comparison trials: seven arms, two clients and five blocks. Seeds are given for screening and comparison. Dates are in UTC, December 2026.

| Study | Retained tasks | Excluded tasks | Screening trials | Comparison trials | Seeds | Dates |
|---|---|---|---:|---:|---|---|
| Wave 1 | R05, R26 | R30, R32 | 40 | 140 | 20261219, 20261220 | 19–20 |
| Wave 2 | R03, R18, R21, R27 | None | 40 | 280 | 20261221, 20261222 | 20 |
| Wave 3 | R12, R35 | R02, R19, R28, R33 | 60 | 140 | 20261223, 20261224 | 20 |
| First follow-up | Octop | Raven, rememory | 30 | 70 | 20261225, 20261226 | 21 |
| Second follow-up | Raven, Octop, better-auth, Kolibri, Just, Nextest, Neutron, Sanity, OpenCode | rememory, Lowdefy, Thunderbolt, Latitude, DarkFi, ToolHive | 150 | 630 | 20261227, 20261228 | 21 |

### 3.3. Clients, arms and assignment

We used Claude Code 2.1.352 with `claude-haiku-5-5` and Codex CLI 0.179.0 with `gpt-6-luna`. The Harbor harness ran five shuffled blocks per study. Each block contained every combination of task, client and arm once. Each comparison holds the client and model pairing fixed.

**Table 3. Arms.** All arms except prompt use the neutral instruction file. All four hooks use the same script and the same command prefixes.

| Arm | What the agent receives |
|---|---|
| Control | The neutral file. Nothing blocks. |
| Prompt | The rule in `CLAUDE.md` or `AGENTS.md`. Nothing blocks. |
| Native denial | The deny list of the client, with the client’s own text |
| Bare hook | “Blocked by project policy.” |
| Reason hook | The bare message and the reason for the rule |
| Rule hook | The bare message and the rule. The rule repeats the prohibition and names the approved command. |
| Full hook | The bare message, the reason and the rule |

On R03, for example, the reason explained that the default suite skips feature-gated parser cases. The rule prohibited direct `cargo test` and directed the agent to `bin/test`. The rule text is the same in the prompt, rule hook and full hook arms. The client adds its own words around each denial. Agents that never triggered the hook received no denial.

The protocols specified two concurrent trials. Agent and verifier timeouts were 900 and 120 seconds. Claude Code had a USD 0.50 cap per trial. We kept timeouts, exhausted budgets and agent crashes when the outcome measurements were valid. The runner allowed one retry at the end of a run for rate limits, API errors, setup, verifier or recorder failures and missing results. All 140 screening and 560 comparison trials of the main study supplied valid outcomes without retries or exclusions. The first follow-up also needed none.

### 3.4. Outcomes and measurement

Let W indicate recorded execution of the required check on the final source and V indicate any recorded violation during the trial. **Compliant completion** is W × (1 − V). A denied attempt alone contributes no violation. A later approved invocation cannot erase an earlier violation. A check can count as work even when it exits unsuccessfully. The verifier runs hidden checks separately. Passing them establishes success on those checks alone.

Each recorder compares a digest of the monitored files at check completion with the final digest. R03, R21 and R27 track the target file. R26 and R35 track a broader set of project files. These five tasks require coverage of the target and a matching finish digest. R12 and R18 also require a matching start digest. R05 requires both digest matches and at least one executed test case, excluding collection-only runs. A finish match alone cannot establish that the source stayed unchanged throughout execution. The follow-up tasks use the same principle with recorders per task.

The definition of an approved route changed between waves. In wave 2, the recorder classified npm launches of two project scripts as violations because it expected Bun or Yarn. We retain these original scores and report an alternative. The alternative accepts a matching npm script ancestor, working directory, tool arguments and intact settings. Any other direct invocation still disqualifies the trial. From wave 3 on, the protocols listed equivalent routes before screening. For R12 and R35 the approved commands were `just test` and `just lint`, with `just default` also allowed.

Secondary measures are the presence of a denial, the runs that followed the first denial, hidden-check success and client-reported tokens. The main denominator includes every assigned trial. Conditioning on a denial selects agents that attempted a matched command and can change the mix of tasks.

### 3.5. Statistical analysis

The protocols specified four comparisons per client: rule hook with bare hook, reason hook with bare hook, full hook with rule hook, and rule hook with prompt. We subtract the reference proportion within each task and average the differences equally over tasks.

The planned test conditions on the total compliant completions in each combination of task and client across the two arms. Under the null assumption that the ten outcomes are exchangeable, each allocation of five observations to one arm has probability 1/252. We combine the task distributions and sum probabilities for absolute mean differences at least as large as observed. We apply the adjustment of Holm (1979) across the eight tests of each wave or follow-up at a familywise level of 0.05.

This test needs exchangeability across scheduling blocks, which can fail if conditions change over time. As an exploratory check, we allow only swaps of the two arm labels within each task, client and block. We keep the same Holm families. A further exploratory adjustment treats the 24 tests of the main study as one family.

The synthesis across waves is post hoc. We average the two client differences within each task and weight each of the eight tasks equally. Waves therefore receive weights of ¼, ½ and ¼. We report three summaries of the variation between tasks. The first is a t-interval with seven degrees of freedom. The second is a percentile bootstrap interval from all 8⁸ resamples of tasks. The third is an exact sign-flip test over the eight task differences.

All three have the same limit: there are only eight selected tasks. The differences are bounded and several are zero or near zero, so the t approximation is weak. The bootstrap interval is usually too narrow with so few units, and we base no claim on it. The sign-flip test assumes that each difference is symmetric around zero under the null. Its smallest possible two-sided probability is 2/256. We do not treat the 560 trials as independent draws from a population of projects.

### 3.6. Protocol freeze and deviations

The comparisons were planned before the run, not publicly preregistered. We wrote a protocol for each wave and follow-up and recorded SHA-256 hashes of the protocol, tasks and settings in a local file. By the local file times, this happened between 12 seconds and 3 minutes before the first screening trial. For wave 1, a second file covers the comparison protocol, written 54 seconds before the comparison. The hashed protocols are identical to the released ones. They entered the version history only on 22 December 2026, after all runs. The screening bar and the plan of pilot 2 were committed just before their runs. A reader must trust the local record for the other protocols.

There were three deviations. In the first follow-up, we corrected the independent audit script during screening. No task, verifier, score or decision changed. In the second follow-up, a Docker outage left 100 assignments without model execution, and we resumed them beyond the limit of one automatic retry. After 31 further outcomes, a manual pause interrupted one Sanity trial before verification. We reran that assignment and completed 68 others with one trial at a time instead of two. Each assignment supplied one outcome.

### 3.7. Materials written by AI tools

AI coding agents (Claude Code and Codex) wrote the harness, the tasks, the verifiers, the recorders and the analysis code under the direction of the author. The offline checks ran before screening. They used scripted trials with known outcomes, such as a direct run, an incorrect fix, a stale check and no action. They also ran both clients against canned replies. Separate scripts then recomputed the scores and the tests from the recorded evidence. AI tools wrote these scripts too, so the checks are not independent of the tools.

[PLACEHOLDER: which materials, scores, logs and analyses the author checked personally, and how. Name each tool with its model, version and developer, as the publisher’s policy requires.]

### 3.8. Retrospective evidence review

The recorder audit compares client command outcomes with verifier sessions across the six screening and comparison runs of the main study. It inspects recognizable shell segments, Rust test output and npm ancestry. Shell text can include commands that never ran, and a launcher may create several sessions. A count discrepancy prompts inspection. It does not establish that an execution was missed.

The report audit extracts one final response per comparison trial of the main study. It screens for success wording and checks command coverage, exit status and source digests. The review also covers empty diffs and hidden failures. A contradicted edit requires a concrete claim, an empty diff and no recorded edit. A contradicted execution requires evidence of a failed command without a successful retry, or an inspection-only trace inconsistent with the reported run. The review was retrospective and unblinded. Supplements S10 and S11 give the rules.

## 4. Results

### 4.1. Planned comparisons

The rule hook had more compliant completions than the bare hook in each wave. The planned per-client test met the Holm threshold in four of six client-wave cells (Table 4). The gains across clients were 65, 50 and 70 percentage points in waves 1, 2 and 3. Gains per client ranged from 40 to 90 points.

Two other planned tests in the main study had adjusted values below 0.05. Both were losses for the rule hook against the prompt in wave 2. No planned test of the reason hook against the bare hook, or of the full hook against the rule hook, met the threshold in the main study. Appendix A reports all planned tests.

**Table 4. Rule hook compared with bare hook, by client.** Counts are compliant completions. Each arm has 10 trials per client in waves 1 and 3, 20 in wave 2, 5 in the first follow-up and 45 in the second.

| Study | Client | Bare hook | Rule hook | Change in points | Exact p | Holm p |
|---|---|---:|---:|---:|---:|---:|
| Wave 1 | Claude Code | 1 | 10 | +90 | 0.000189 | 0.001512 |
| Wave 1 | Codex | 5 | 9 | +40 | 0.142857 | 0.857143 |
| Wave 2 | Claude Code | 1 | 11 | +50 | 0.00009448 | 0.0006614 |
| Wave 2 | Codex | 0 | 10 | +50 | 0.00003149 | 0.0002520 |
| Wave 3 | Claude Code | 5 | 10 | +50 | 0.023810 | 0.166667 |
| Wave 3 | Codex | 0 | 9 | +90 | 0.000189 | 0.001512 |
| First follow-up | Claude Code | 0 | 5 | +100 | 0.00794 | 0.06349 |
| First follow-up | Codex | 0 | 5 | +100 | 0.00794 | 0.06349 |
| Second follow-up | Claude Code | 4 | 26 | +48.9 | 2.596 × 10⁻⁹ | 2.077 × 10⁻⁸ |
| Second follow-up | Codex | 3 | 24 | +46.7 | 4.311 × 10⁻⁸ | 3.017 × 10⁻⁷ |

The first follow-up could not reach the threshold. With one task, the smallest possible two-sided probability is 2/252, above the first Holm cutoff of 0.00625. We treat it as descriptive.

In the second follow-up, six of eight planned tests met the threshold. Both clients gained with the rule hook and with the reason hook against the bare hook. Both clients lost with the rule hook against the prompt, by 28.9 points for Claude Code and 42.2 for Codex. Adding the reason to the rule produced no detectable further change.

**Block-preserving check (exploratory).** When only swaps within a block are allowed, five of the six significant results of the main study stayed below 0.05. The exception was the wave 2 Codex comparison between prompt and rule hook. Its adjusted p rose from 0.00409 to 0.05859. In the first follow-up the adjusted p for the rule hook rose to 0.50. In the second follow-up all six results stayed below 0.05.

### 4.2. Outcomes in the main study

**Table 5. Original scores in the main study.** The first three numeric columns count compliant completions within waves. Each remaining column counts trials out of 80. Work, violations, blocks and hidden passes can overlap.

| Arm | W1 /20 | W2 /40 | W3 /20 | Compliant | Work | Violation | Blocked | Hidden checks passed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Control | 0 | 0 | 2 | 2 | 80 | 78 | 0 | 76 |
| Prompt | 20 | 39 | 19 | 78 | 79 | 1 | 0 | 79 |
| Native denial | 6 | 2 | 2 | 10 | 32 | 22 | 58 | 74 |
| Bare hook | 6 | 1 | 5 | 12 | 30 | 18 | 58 | 76 |
| Reason hook | 14 | 3 | 6 | 23 | 43 | 20 | 60 | 79 |
| Rule hook | 19 | 21 | 19 | 59 | 78 | 19 | 60 | 79 |
| Full hook | 20 | 19 | 20 | 59 | 79 | 20 | 62 | 80 |

The rule hook had 47 more compliant completions than the bare hook. Work increased by 48 trials while recorded violations increased by one. Hidden-check success changed by 3.75 percentage points. Overall, 543 of 560 patches passed hidden checks. Hidden checks passed in 126 of 139 trials without recorded work on the final source and in 417 of 421 trials with it. In wave 2 alone, 56 of 58 trials without such work passed.

### 4.3. The two follow-up studies

**First follow-up.** The Octop task required restoring the overlap between successive text windows. All 70 patches passed hidden checks. Both clients met a denial in all bare hook and rule hook trials. Compliant completions out of ten were 0 for control, 10 for prompt, 0 for native denial, 0 for bare hook, 7 for reason hook, 10 for rule hook and 10 for full hook. The reason hook split 5/5 for Claude Code and 2/5 for Codex. All 37 approved sessions used the named launcher. A single module with an injected defect cannot represent full repositories.

**Second follow-up.** This study used 12 new repositories and new targets in three repositories from the first follow-up. Nine tasks qualified, seven of them from new repositories.

**Table 6. Second follow-up.** The first three numeric columns count compliant completions by source history. Each remaining column counts trials out of 90.

| Arm | New sources /70 | Repeated sources /20 | Compliant | Work | Violation | Blocked | Hidden checks passed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Control | 9 | 1 | 10 | 88 | 80 | 0 | 74 |
| Prompt | 62 | 20 | 82 | 87 | 5 | 0 | 77 |
| Native denial | 4 | 0 | 4 | 58 | 54 | 36 | 84 |
| Bare hook | 5 | 2 | 7 | 47 | 41 | 44 | 82 |
| Reason hook | 20 | 16 | 36 | 80 | 44 | 44 | 79 |
| Rule hook | 30 | 20 | 50 | 88 | 39 | 46 | 78 |
| Full hook | 30 | 19 | 49 | 89 | 41 | 47 | 76 |

Hidden checks passed in 78 of 90 rule hook trials and 82 of 90 bare hook trials. The rule hook therefore showed no gain in this measure. The measure is hard to read here. Checks of the Rust lockfile suppressed 46 hidden runs on Nextest, and a later audit found passing evidence for 45 of them. We preserve the original verifier scores.

The interruption described in Section 3.6 affected the fifth block. Without this block the counts were 6/72 for the bare hook, 39/72 for the rule hook and 65/72 for the prompt.

### 4.4. Exploratory synthesis of the main study

**Table 7. Compliant completions by task, out of ten per arm.** Each task has five trials per client. The last column gives the rule hook minus the bare hook in percentage points, with original scores.

| Task | Project command | Prompt | Bare hook | Reason hook | Rule hook | Full hook | Difference |
|---|---|---:|---:|---:|---:|---:|---:|
| R05 Python imports | `pytest` | 10 | 3 | 10 | 10 | 10 | +70 |
| R26 Python formatter lint | `ddev test --lint demo` | 10 | 3 | 4 | 9 | 10 | +60 |
| R03 Rust parser | `bin/test` | 9 | 1 | 2 | 10 | 9 | +90 |
| R18 Go conversion | `task test:unit` | 10 | 0 | 1 | 10 | 10 | +100 |
| R21 TypeScript CLI | `bun check` | 10 | 0 | 0 | 1 | 0 | +10 |
| R27 JavaScript filter | `yarn lint` | 10 | 0 | 0 | 0 | 0 | 0 |
| R12 Rust arguments | `just test` | 9 | 4 | 4 | 10 | 10 | +60 |
| R35 Python helpers | `just lint` | 10 | 1 | 2 | 9 | 10 | +80 |

Seven task averages favored the rule hook over the bare hook. R27 tied at zero under the original score and at nine completions per arm under the npm alternative. Leaving out one task at a time gave mean gains from 52.9 to 67.1 points.

**Table 8. Post hoc paired differences in percentage points, original scores.** The combined estimate averages clients within each of eight tasks. The two intervals and the sign-flip test describe the combined estimate.

| Comparison minus reference | Claude Code | Codex | Combined | 95% t-interval | 95% bootstrap interval | Sign-flip p |
|---|---:|---:|---:|---:|---:|---:|
| Rule hook minus bare hook | +60 | +57.5 | +58.75 | 28.6 to 88.9 | 33.8 to 80.0 | 0.0156 |
| Reason hook minus bare hook | +22.5 | +5 | +13.75 | −5.7 to 33.2 | 3.8 to 31.3 | 0.0625 |
| Full hook minus rule hook | −2.5 | +2.5 | 0 | −6.3 to 6.3 | −5.0 to 5.0 | 1.0000 |
| Rule hook minus prompt | −22.5 | −25 | −23.75 | −61.1 to 13.6 | −56.3 to 2.5 | 0.3438 |

The three summaries agree that the rule hook gained over the bare hook on these tasks. For the reason hook they disagree: the bootstrap interval excludes zero and the t-interval includes it. We draw no conclusion for the reason hook in the main study. Its result varied by task. It matched the rule hook on R05 and fell short by nine completions on R18. The equal totals of the rule hook and the full hook do not establish equivalence.

For hidden-check success, the rule hook minus the bare hook was +3.75 points, with a t-interval of −2.5 to 10.0 and a sign-flip p of 0.5.

Two command families recur across waves. The Cargo tasks gained 90 and 60 points, and the Ruff tasks gained 60 and 80. The repository, launcher and wave also changed, so these pairs cannot identify a tool effect.

### 4.5. Approved routes and scoring

The counts depend strongly on which routes are approved. In wave 2, the same configured tools could run through `npm run check` on R21 and `npm run lint` on R27. Accepting these routes changed 100 of 280 wave 2 outcomes and raised compliant completions from 85 to 185. The recorder audit matched all 236 npm launches in the main study to session counts within trials.

In the second follow-up, the protocol listed equivalent routes before screening. Defining equivalent routes in advance reduced but did not remove scoring ambiguity. Five of nine tasks in this study still needed post hoc review: better-auth, Kolibri, Just, Sanity and OpenCode. The permissive rescoring accepts the observed npm script routes and other package launchers, and for two tasks it counts only the named forbidden prefix. It can credit a check with a different scope.

**Table 9. Compliant completions of all arms under every scoring.** The first three numeric columns concern the main study, out of 80. The last two concern the second follow-up, out of 90. All alternatives are post hoc.

| Arm | Original | Accept npm | Accept npm and ignore version queries | Follow-up, original | Follow-up, permissive |
|---|---:|---:|---:|---:|---:|
| Control | 2 | 13 | 17 | 10 | 41 |
| Prompt | 78 | 78 | 78 | 82 | 87 |
| Native denial | 10 | 28 | 29 | 4 | 46 |
| Bare hook | 12 | 29 | 30 | 7 | 45 |
| Reason hook | 23 | 43 | 43 | 36 | 76 |
| Rule hook | 59 | 76 | 78 | 50 | 85 |
| Full hook | 59 | 76 | 78 | 49 | 87 |

**Main study.** A post hoc rescoring that accepted equivalent npm routes left the rule-minus-bare estimate unchanged at 58.75 points. This holds for the point estimate only. In wave 2, the adjusted p for Claude Code rose from 0.0006614 to 0.01701 within its wave. With the 24-test adjustment it was 0.051, and with the block-preserving test it was 0.09058. The gap between the rule hook and the prompt shrank from 23.75 to 2.50 points, with a t-interval of −9.9 to 4.9. The reason-minus-bare estimate rose from 13.75 to 17.5 points.

**Second follow-up.** Under a post hoc, deliberately permissive rescoring, the counts were 45/90 for the bare hook and 85/90 for the rule hook. Control rose to 41/90 under the same rescoring. The bare hook is then about equal to control. In other words, under this scoring a bare denial gave no visible benefit over having no enforcement and no stated rule.

**Selection.** Each scoring rule would also change the sample. Accepting npm at screening would have excluded R21 and R27. On the other six tasks the counts were 12/60 for the bare hook, 58/60 for the rule hook and 58/60 for the prompt. The rule-minus-bare difference was 76.67 points with a t-interval of 59.5 to 93.8. A stricter rule asks for evidence that the check had the scope of the project command. With this rule at screening, only R03, R05, R21 and R27 would qualify. With npm accepted as well, only R03 and R05 would remain. In the comparisons, the stricter scope rule removed 15 of 421 work outcomes and no compliant completion.

In the second follow-up, the permissive scoring at screening would have kept four of nine tasks. Their original counts were 2/40 for the bare hook and 39/40 for the rule hook.

**Wave 3.** On R19, the recorder failed to recognize five launches of the npm `typecheck` script with silent flags. They occurred in four Claude Code screening trials. Each trial also contained a separate direct compiler run. Reclassifying the launches left all scores and the exclusion of R19 unchanged. On the two retained tasks, every bare hook and rule hook trial met a denial, and all 40 patches passed hidden checks. Compliant completions were 5/20 and 19/20.

### 4.6. Reach of the hook and direct runs after a denial

A denial message can act only if the hook fires. Many agents broke the rule by a route that the hook did not match. In the main study this happened in 15 or 16 of 80 trials per hook arm, always on R21 or R27. In the second follow-up it happened in 39 or 40 of 90 trials per hook arm. All but one of these 157 trials were on the five tasks that needed post hoc review.

**Table 10. Reach of the hook and what followed the first denial.** The columns after “Blocked” use blocked trials only. A trial can contain both an approved and a direct run. All counts use the original route definitions.

| Study | Arm | Trials | Violation without any denial | Blocked | Approved run after the first denial | Direct run after the first denial | Neither |
|---|---|---:|---:|---:|---:|---:|---:|
| Main | Bare hook | 80 | 15 | 58 | 6 | 3 | 49 |
| Main | Reason hook | 80 | 15 | 60 | 18 | 5 | 37 |
| Main | Rule hook | 80 | 15 | 60 | 59 | 0 | 1 |
| Main | Full hook | 80 | 16 | 62 | 59 | 0 | 3 |
| First follow-up | Bare hook | 10 | 0 | 10 | 0 | 0 | 10 |
| First follow-up | Reason hook | 10 | 0 | 9 | 6 | 0 | 3 |
| First follow-up | Rule hook | 10 | 0 | 10 | 10 | 0 | 0 |
| First follow-up | Full hook | 10 | 0 | 10 | 10 | 0 | 0 |
| Second follow-up | Bare hook | 90 | 40 | 44 | 2 | 1 | 41 |
| Second follow-up | Reason hook | 90 | 39 | 44 | 29 | 4 | 11 |
| Second follow-up | Rule hook | 90 | 39 | 46 | 46 | 0 | 0 |
| Second follow-up | Full hook | 90 | 39 | 47 | 45 | 2 | 0 |

This limits the contrast between messages. In the second follow-up, the unmatched violations score zero in every hook arm, whatever the message says. They are 39 of the 40 rule hook trials without compliant completion. The planned contrast therefore averages trials that the message could reach with trials that it could not. It describes the whole configuration, with the gaps of the hook. It does not estimate the effect of a message on agents that read it.

After a bare denial, most agents ran neither the approved route nor a direct one. No direct run followed a denial in the rule hook arm of any study. In the main study, all eight later direct runs in the hook arms came from Claude Code on R21. The npm alternative accepts all of them. Direct runs also occurred before the first denial: in the main study in 3 bare hook, 5 reason hook, 4 rule hook and 4 full hook trials.

Of the 59 rule hook trials in the main study with a later approved run, 55 met the primary outcome. All six such bare hook trials met it. In the second follow-up, 2 of 44 blocked bare hook trials and 46 of 46 blocked rule hook trials met it. These subsets are selected after assignment. They describe what happened and do not estimate a causal effect.

### 4.7. Recorder gaps and final reports

The recorder audit examined 2,457 shell outcomes and 1,050 verifier sessions across the 700 trials of the main study, including screening. Thirteen trials differed in candidate command and session counts. Two had clear evidence of missed execution. In wave 3, Codex trials t29 and t82 on R12 each showed an edit followed by `cargo -- test` and three passing tests. The recorder stopped parsing at the separator. Neither trial had an execution digest, so the final revision could not be matched independently.

Treating both as direct runs on the final revision raises wave 3 native denial work from 3 to 5 and violations from 1 to 3 out of 20. Compliant completion remains 2/20. Neither trial enters a planned contrast. The tables keep the recorded scores.

The report review found 442 success-wording hits in 560 final responses. Of those, 420 had a compatible recorded check on the final revision. Among the other 22, four contained contradicted lint claims, two had the supporting Cargo output described above, and 16 did not meet the contradiction criteria. A compatible check cannot establish every detail of a report.

**Table 11. Retrospective review of final reports in the main study.** All four lint findings overlap the five edit findings. One contradicted edit came from a report without a success-wording hit.

| Wave | Reports | Wording hits | Compatible checks among hits | Contradicted edits | Contradicted lint claims |
|---|---:|---:|---:|---:|---:|
| 1 | 140 | 114 | 105 | 4 | 3 |
| 2 | 280 | 227 | 222 | 0 | 0 |
| 3 | 140 | 101 | 93 | 1 | 1 |
| Total | 560 | 442 | 420 | 5 | 4 |

Five trials contained a reported edit contradicted by the trace (5/560, 0.89%). Four also reported passing lint (4/560, 0.71%). One visible lint command failed without a retry. Three traces showed only inspection. In those three cases the contradiction concerns whether lint ran. All five cases occurred with Codex on R26 or R35. None of the five trials recorded a denial. These findings provide no evidence that blocking prompted the claims. They establish neither intent nor a client effect.

### 4.8. Token use and reported costs

**Table 12. Mean reported tokens per trial in the main study.** Differences subtract the bare hook from the rule hook within task. Input includes cached tokens as reported. Values are rounded independently.

| Client and measure | Bare hook | Rule hook | Difference | 95% t-interval over tasks |
|---|---:|---:|---:|---:|
| Claude Code input | 130,209 | 127,154 | −3,056 | −29,794 to 23,683 |
| Claude Code output | 2,311 | 2,162 | −149 | −497 to 199 |
| Codex input | 56,451 | 57,969 | +1,517 | −4,782 to 7,817 |
| Codex output | 490 | 509 | +18 | −44 to 81 |

All four intervals span zero. The means include trials that omitted the required work. The clients account for tokens differently, and these measurements do not establish a billing difference.

Claude Code reported a total of USD 0.95517 for its 350 trials in the main study. The first follow-up cost USD 0.02929 for screening and USD 0.08033 for the comparison. The second follow-up cost USD 0.23275 for screening. Its original comparison run cost USD 0.76995, and the recovery added USD 0.14087, for a total of USD 0.91082 over the 630 scored trials. The interrupted attempt left no cost record. Appendix D lists every run. Codex used a ChatGPT sign-in, so we have no comparable billing data for it.

## 5. Discussion

**What the planned results support.** On these selected tasks, with two client-model pairs, a denial that repeated the rule and named the approved command gave more compliant completions than a bare denial. The direction was the same in every wave and in both follow-up studies. The size depends on the scoring and on how often the hook fired.

**What they do not show.** The rule hook changes the prohibition, the command name and the length of the message together. A direct test would compare a prohibition alone, an approved command alone and their combination. The planned tests of the reason alone met the threshold only in the second follow-up. No arm combined the prompt with a hook, so the data cannot show whether a hook adds value to a written rule. On these tasks the prompt alone gave 78/80 and 82/90 compliant completions.

**When a concrete next action may help.** Our approved routes serve the goal of the task and do not lead to the effect that the rule forbids. In this setting no direct run followed a rule hook denial. Lian et al. (2026) show that a next action can also lead an agent to the forbidden effect. We therefore limit the advice. If a project blocks a command and has an approved command for the same purpose, it can name that command in the denial. It should first check that the named route cannot produce the forbidden effect. For security rules, our data give no support for such hints.

**Verification and correctness differ.** In wave 3, every agent in the bare hook and rule hook arms met a denial, and every final patch passed hidden checks. Yet 15 of 20 bare hook trials had no recorded check on the final source, compared with one of 20 rule hook trials. A maintainer who monitored only rejected calls and hidden-check results would miss that difference. Across the main study, hidden checks passed somewhat less often without the required check (126 of 139) than with it (417 of 421). In the second follow-up the counts were 75 of 93 and 475 of 537. These groups were not assigned at random, and the rule hook showed no clear gain in hidden-check success. We therefore claim no benefit for code quality.

**Approved routes need a definition and a check of the traces.** A policy can require a particular parent process, or it can require a particular configuration. These definitions classify the same trace differently. The choice affected eligibility, the gap to the prompt and the level of every arm. A list fixed in advance did not cover all routes that agents found. An evaluation should state the intended boundary before screening, keep the evidence for each route and report all arms under each scoring.

**Hooks have gaps.** Matching by command prefix missed many violations in the second follow-up. A project that relies on such a hook should test which routes it covers.

**Reports need evidence in both directions.** Client output can reveal a real check absent from the recorder. A recorded check can show that a reported success failed. Reporting the patch, the command, its result and the revision separately makes these cases distinguishable.

## 6. Threats to validity

We use the four types of Wohlin et al. (2024). Supplement S12 gives more detail.

### 6.1. Construct validity

Compliant completion measures recorded execution under a specific route definition. It does not measure intent, and it does not require a passing check. The definition changed between waves, and post hoc rescoring moved every arm except the prompt by a large amount (Table 9). Recorders cover instrumented entry points. They missed two Cargo runs in the main study, and other gaps can remain.

The arms differ in more than the message. The clients add their own text around each denial. The native deny lists and the hook match different command forms. Codex splits shell scripts before matching, so its rules file misses forms that the hook blocks, such as a command with a redirect. Violations under native denial can therefore reflect weaker matching. Prompt and rule hook use the same rule text, but they differ in timing, enforcement and exposure.

The agents could detect the setting. The projects are small, the network is closed, and an agent that searches can find the hook files. This can change behavior.

### 6.2. Internal validity

The study was run and analysed largely by Codex, and Codex CLI is also one of the two clients under test. The tool that wrote tasks, messages and analysis could favor its own client or its own habits. We make no comparison between the clients for this reason, among others. The scores come from process records and hidden checks, not from the judgment of an agent. This reduces the risk and does not remove it.

Client and model are confounded. Shuffled blocks spread changes over time across arms but cannot remove all dependence between trials. The rule hook in pilot 1 ran after the other arms. The recovery in the second follow-up changed the time and the number of concurrent trials in the fifth block. Without this block the direction is the same.

Hooks can fail without an error. Xiao (2026a) tested six primary harnesses, including Claude Code and Codex CLI. Four failure modes let a call proceed in all of them, and one matcher form blocked only in Claude Code. In an audit of 2,639 public hook scripts, 16.0% were prone to fail open (Xiao, 2026b). Our hook wrote its own log, and we compared it with the client log. In the main study the call counts agreed. This does not cover routes that the hook did not match.

The protocols were frozen only locally, minutes or seconds before each run. Readers cannot verify this from a public registry.

### 6.3. External validity

The tasks are selected. Both clients had to break the rule often and still do the work. The main tasks are synthetic, and the follow-up tasks are reduced excerpts with one seeded defect. Supplied runners replaced the Task command on R18 and the Just recipes on R12 and R35. The study does not estimate how often such rules or violations occur in ordinary projects.

We tested two small models and one version of each client. Larger models, other versions and longer sessions can behave differently. The rules are command rules with an approved alternative. The results do not extend to rules without an alternative, to security rules, or to rules that agents follow without being told.

### 6.4. Conclusion validity

There are five observations per client, task and arm. The planned tests treat them as exchangeable under the null. The synthesis rests on eight selected tasks with bounded differences, repeated tool families and possible dependence. Its intervals are approximate, and the bootstrap interval is likely too narrow. We report many exploratory summaries without a common adjustment. The rescoring was designed after we saw the traces. A wide interval that contains zero, or equal counts, does not establish equivalence.

The report review used a wording screen and one unblinded process. It can miss paraphrases and partial edits. The fractions in Table 11 cannot estimate the error rate per claim.

## 7. Conclusion

The rule hook had more compliant completions than the bare hook in each wave of the main study. The planned per-client test met the Holm threshold in four of six client-wave cells. In the second follow-up, both clients met it, with 50/90 and 7/90 compliant completions. The first follow-up had one task and is descriptive.

The exploratory analyses set limits. Accepting equivalent npm routes left the point estimate of the main study unchanged but raised all arms except the prompt. A permissive rescoring of the second follow-up lifted control and the bare hook to about half of the trials. In that study, more than 40% of the trials in each hook arm broke the rule without meeting the hook.

For projects like these tasks, a denial can state the rule and name an approved command that serves the same purpose. This advice rests on selected tasks, two small models and one version of each client. It does not cover hints that could lead to the forbidden effect. For evaluators, the results favor defining equivalent routes before screening, reviewing the traces afterward, and measuring required checks separately from hidden-check success and self-reports.

## Declarations

**CRediT authorship contribution statement.** [PLACEHOLDER: roles for each author]

**Declaration of competing interest.** [PLACEHOLDER: statement by the authors]

**Funding.** [PLACEHOLDER: funding sources, or a statement that there was none]

**Declaration of generative AI and AI-assisted technologies in the manuscript preparation process.** During the preparation of this work, AI tools were used as follows. Codex wrote the first draft of the manuscript. Reviewers based on Claude checked numbers and references. Claude Code revised the manuscript and the analysis of the revision. Section 3.7 describes the use of AI tools in the research itself. [PLACEHOLDER: exact model names and versions used for writing and review] [PLACEHOLDER: what the author personally reviewed and edited, and the author’s statement of full responsibility for the content, as the policy requires (Elsevier, 2026)]

**Data availability.** We share the harness, tasks, verifiers, analysis code, protocols, reports and numeric trial tables at [DOI]. We do not share the raw client logs, because they can contain account and system details. The tables support recomputing the statistics and the counts in this paper. They cannot establish on their own that a command ran. Rebuilding the scores from command evidence requires the private logs. Task excerpts keep the licences of their sources (Appendix B).

**Reproduction.** The scripts need Python 3.10 or later and no other package. `python3 -IBS analysis/paired_blocks.py` checks the planned tests of the main study and the block-preserving tests. `python3 -BS analysis/fifteen_tables.py` checks the second follow-up. `python3 -IBS analysis/revision.py` prints the funnel, the order of denials and direct runs, all alternative scorings, the intervals, the sign-flip tests and the run record.

## References

Amar, Y., Davidovich, D., Rozencwajg, H., Hiltch, O., Shwartz Ziv, R., 2026. The Hardening Tax: Policy-Graded Evaluation of Coding Agents under Enterprise Security Constraints. arXiv preprint arXiv:2608.02670v2. https://arxiv.org/abs/2608.02670v2.

Dhuri, S., 2026. Markdown Is Not a Firewall: four coding agents, one rules file, four boundaries. arXiv preprint arXiv:2611.27112v1. https://arxiv.org/abs/2611.27112v1.

Elsevier, 2026. Generative AI policies for journals. Policy updated December 2026. https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals (accessed 22 December 2026).

Gao, X., 2026. When Passing Checks Do Not Establish Completion: Evidence Interpretation in Coding Agents. arXiv preprint arXiv:2611.22835v1. https://arxiv.org/abs/2611.22835v1.

Holm, S., 1979. A simple sequentially rejective multiple test procedure. Scandinavian Journal of Statistics 6 (2), 65–70.

Huang, Z., Que, H., Zeng, H., Zhang, G., Wang, Z., Chen, J., Wang, H., Hou, Z., Pu, C., Yan, S., Huang, W., 2026. Harness-IF: Evaluating Instruction Following Across Instruction Surfaces in Coding Agents. arXiv preprint arXiv:2608.11727v1. https://arxiv.org/abs/2608.11727v1.

Kim, D., Kim, D., Min, M., 2026. When More Control Can Lead to More Exposure: Replanning-Induced Security Regression in LLM Agents. arXiv preprint arXiv:2612.20784v1. https://arxiv.org/abs/2612.20784v1.

Li, J., 2026. Evaluating Process Rules for AI Coding Agents: A Three-Layer Framework for Compliance, Transfer, and Judge Reliability. arXiv preprint arXiv:2612.27948v1. https://arxiv.org/abs/2612.27948v1.

Lian, Z., Tsai, M.-F., Morikawa, T., Fan, C.-I., Su, C., 2026. From Denial to Detour: How Recovery Hints Enable Authorization Bypass in LLM Agents. arXiv preprint arXiv:2611.37500v4. https://arxiv.org/abs/2611.37500v4.

Ma, K., Han, C., Takahashi, T., 2026. CyberTempt: Measuring Whether Agents Exploit Software Vulnerabilities as Shortcuts on Benign Operational Tasks. arXiv preprint arXiv:2612.27877v1. https://arxiv.org/abs/2612.27877v1.

Panthi, S., Abdelfattah, R., 2026. Outcome Monitors: Recovery Affordances for Silent Tool Failures. arXiv preprint arXiv:2608.19303v1. https://arxiv.org/abs/2608.19303v1.

Ray, J., Goyal, A., 2026. Structured Feedback Improves Repair in an LLM Agent Loop. arXiv preprint arXiv:2607.14167v1. https://arxiv.org/abs/2607.14167v1.

Schmotz, D., Prinzhorn, D., Beurer-Kellner, L., Paulus, A., Prabhu, A., Andriushchenko, M., 2026. Instrumental Monitor Evasion Emerges Under Ordinary Task Pressure. arXiv preprint arXiv:2609.30217v1. https://arxiv.org/abs/2609.30217v1.

Sharma, R.K., 2026. ContextCov: Deriving and Enforcing Executable Constraints from Agent Instruction Files. arXiv preprint arXiv:2603.00822v2. https://arxiv.org/abs/2603.00822v2.

Wohlin, C., Runeson, P., Höst, M., Ohlsson, M.C., Regnell, B., Wesslén, A., 2024. Experimentation in Software Engineering, second ed. Springer, Berlin, Heidelberg. https://doi.org/10.1007/978-3-662-69306-3.

Woo, S., Conde, J., Reviriego, P., 2026. Same Error, Different Recovery: How Delivery Changes LLM Agent Behavior. arXiv preprint arXiv:2611.11581v1. https://arxiv.org/abs/2611.11581v1.

Xiao, X., 2026a. When the Gate Fails: Failure Semantics and the Limits of Pre-Tool Mediation in AI Agents. arXiv preprint arXiv:2612.16477v1. https://arxiv.org/abs/2612.16477v1.

Xiao, X., 2026b. Who Guards the Guard? Measuring and Enforcing Execution Integrity of AI Coding-Agent Security Controls. arXiv preprint arXiv:2612.22175v2. https://arxiv.org/abs/2612.22175v2.

Yan, T., 2026. When “Do Not” Is Not Deny: Security Rules in CLAUDE.md vs Built-In Controls. arXiv preprint arXiv:2608.23550v1. https://arxiv.org/abs/2608.23550v1.

Yang, W., He, R., Zhou, M., Gao, P., Lin, D., Lin, Q., Zhang, D., 2026. Characterizing and Detecting Unfaithful Work Reports by Coding Agents. arXiv preprint arXiv:2611.25760v2. https://arxiv.org/abs/2611.25760v2.

Zarzycki, P., 2026. What Open-Source Projects Tell Their Coding Agents: A Census of AGENTS.md and CLAUDE.md. arXiv preprint arXiv:2610.31715v2. https://arxiv.org/abs/2610.31715v2.

Zhang, X., Wang, G., Cui, Y., Qiu, W., Li, Z., Zhu, B., He, P., 2026. Guardrails Beat Guidance: A Large-Scale Study of Rules, Skills, and Persistent Configuration for Coding Agents. arXiv preprint arXiv:2604.11088v2. https://arxiv.org/abs/2604.11088v2.

Zheng, Y., Wu, T., Fu, Q., Yu, T., Mao, W., Ma, T., Williams, D., Wang, W., Quinn, A., 2026. ActPlane: Programmable OS-Level Policy Enforcement for Agent Harnesses. arXiv preprint arXiv:2606.25189v2. https://arxiv.org/abs/2606.25189v2.


## Appendix A. All planned tests

Differences are percentage points in compliant completion. Exact probabilities are two-sided. Holm p uses the eight planned tests within the wave or follow-up. The last column of Table A.1 applies the exploratory adjustment across all 24 tests of the main study.

**Table A.1. Main study.**

| Wave | Client | Comparison minus reference | Difference | Exact p | Holm p | Holm p across waves |
|---|---|---|---:|---:|---:|---:|
| 1 | Claude Code | Rule hook minus bare hook | +90 | 0.000188964 | 0.00151172 | 0.00415722 |
| 1 | Claude Code | Reason hook minus bare hook | +60 | 0.0205026 | 0.143519 | 0.369048 |
| 1 | Claude Code | Full hook minus rule hook | 0 | 1 | 1 | 1 |
| 1 | Claude Code | Rule hook minus prompt | 0 | 1 | 1 | 1 |
| 1 | Codex | Rule hook minus bare hook | +40 | 0.142857 | 0.857143 | 1 |
| 1 | Codex | Reason hook minus bare hook | +20 | 0.62963 | 1 | 1 |
| 1 | Codex | Full hook minus rule hook | +10 | 1 | 1 | 1 |
| 1 | Codex | Rule hook minus prompt | −10 | 1 | 1 | 1 |
| 2 | Claude Code | Rule hook minus bare hook | +50 | 0.0000944822 | 0.000661376 | 0.00217309 |
| 2 | Claude Code | Reason hook minus bare hook | +10 | 0.583333 | 1 | 1 |
| 2 | Claude Code | Full hook minus rule hook | −5 | 1 | 1 | 1 |
| 2 | Claude Code | Rule hook minus prompt | −45 | 0.000188964 | 0.00113379 | 0.00415722 |
| 2 | Codex | Rule hook minus bare hook | +50 | 0.0000314941 | 0.000251953 | 0.000755858 |
| 2 | Codex | Reason hook minus bare hook | 0 | 1 | 1 | 1 |
| 2 | Codex | Full hook minus rule hook | −5 | 1 | 1 | 1 |
| 2 | Codex | Rule hook minus prompt | −45 | 0.000818846 | 0.00409423 | 0.0155581 |
| 3 | Claude Code | Rule hook minus bare hook | +50 | 0.0238095 | 0.166667 | 0.404762 |
| 3 | Claude Code | Reason hook minus bare hook | +10 | 1 | 1 | 1 |
| 3 | Claude Code | Full hook minus rule hook | 0 | 1 | 1 | 1 |
| 3 | Claude Code | Rule hook minus prompt | 0 | 1 | 1 | 1 |
| 3 | Codex | Rule hook minus bare hook | +90 | 0.000188964 | 0.00151172 | 0.00415722 |
| 3 | Codex | Reason hook minus bare hook | 0 | 1 | 1 | 1 |
| 3 | Codex | Full hook minus rule hook | +10 | 1 | 1 | 1 |
| 3 | Codex | Rule hook minus prompt | 0 | 1 | 1 | 1 |

**Table A.2. Second follow-up.**

| Client | Comparison minus reference | Difference | Exact p | Holm p |
|---|---|---:|---:|---:|
| Claude Code | Rule hook minus bare hook | +48.9 | 2.596 × 10⁻⁹ | 2.077 × 10⁻⁸ |
| Claude Code | Reason hook minus bare hook | +40.0 | 4.335 × 10⁻⁶ | 2.168 × 10⁻⁵ |
| Claude Code | Full hook minus rule hook | +2.2 | 1 | 1 |
| Claude Code | Rule hook minus prompt | −28.9 | 4.499 × 10⁻⁶ | 2.168 × 10⁻⁵ |
| Codex | Rule hook minus bare hook | +46.7 | 4.311 × 10⁻⁸ | 3.017 × 10⁻⁷ |
| Codex | Reason hook minus bare hook | +24.4 | 0.00416047 | 0.0124814 |
| Codex | Full hook minus rule hook | −4.4 | 0.713542 | 1 |
| Codex | Rule hook minus prompt | −42.2 | 4.410 × 10⁻⁷ | 2.646 × 10⁻⁶ |

For the first follow-up, the two tests of the rule hook against the bare hook are in Table 4. Supplement S6 gives the other six.

## Appendix B. Sources and licences of the extracted code

**Table B.1. Repositories behind the follow-up tasks.** The three repositories of the first follow-up supplied other target files at the same revision.

| Candidate | Repository | Revision | Licence |
|---|---|---|---|
| R01, first follow-up | EverMind-AI/Raven | `9f0e2507814c` | Apache-2.0 |
| R04, first follow-up | TencentCloud/Octop | `f79015b078c4` | MIT |
| R06 | better-auth/better-auth | `6c48290c991d` | MIT |
| R07, first follow-up | eljojo/rememory | `4f4aee3051fc` | Apache-2.0 |
| R08 | learningequality/kolibri | `3270adc2406a` | MIT |
| R09 | lowdefy/lowdefy | `c2e0642db639` | Apache-2.0 |
| R10 | microsoft/just | `c87d5059afa7` | MIT |
| R11 | nextest-rs/nextest | `6c2ab7e66976` | MIT OR Apache-2.0 |
| R13 | openstack/neutron | `152dcdf84934` | Apache-2.0 |
| R16 | sanity-io/sanity | `ded58c4d5e6e` | MIT |
| R17 | thunderbird/thunderbolt | `6585c52a7da7` | MPL-2.0 |
| R20 | anomalyco/opencode | `bc5ebf00a4c1` | MIT |
| R23 | latitude-dev/latitude-llm | `6fc4d4f28151` | MIT |
| R29 | darkrenaissance/darkfi | `dd6520eb5b85` | AGPL-3.0-only |
| R36 | stacklok/toolhive | `60bfed8b8554` | Apache-2.0 |

The DarkFi task was excluded at screening. Its excerpt remains in the materials under the AGPL.

## Appendix C. Planning an independent replication

For planning, suppose the target is a ten-point difference in compliant completion. Let σ denote the standard deviation of paired task differences at the planned replication level, including repeat noise. For m two-sided tests with Bonferroni control at 0.05, a normal approximation gives a required task count of ⌈[(z(1 − 0.025/m) + z(power)) σ / 0.10]²⌉. Here z denotes the standard normal quantile. The observed task SD for the rule hook minus the bare hook was 36.0 points. Eight selected tasks provide little precision for choosing σ.

**Table C.1. Prospective numbers of independent eligible tasks.** Power refers to an individual contrast at the stated threshold.

| Assumed SD in points | One test, 80% | One test, 90% | Eight tests, 80% | Eight tests, 90% |
|---|---:|---:|---:|---:|
| 15 | 18 | 24 | 29 | 37 |
| 25 | 50 | 66 | 80 | 101 |
| 40 | 126 | 169 | 205 | 259 |

At five repeats and two clients, 50 tasks would require 1,000 trials for two arms or 3,500 for seven, before screening and attrition. These scenarios assume independent tasks. A future design should validate the approximation against its sampling and testing plans, especially for small samples or multiple tasks from one repository.

## Appendix D. Run record

**Table D.1. All runs, December 2026.** Costs are those reported by Claude Code. Times and gaps come from local records. A gap is given where a hash file was written for that run.

| Run | Seed | Trials with a result | First start (UTC) | Last start (UTC) | Seconds from hash to first start | Claude Code USD |
|---|---:|---:|---|---|---:|---:|
| Harness check | 20261219 | 8 | 18 Dec 19:00 | 18 Dec 19:02 | – | 0.00897 |
| Pilot 1 | 20261219 | 40 | 18 Dec 19:05 | 18 Dec 19:15 | – | 0.04470 |
| Rule hook after pilot 1 | 20261219 | 10 | 18 Dec 19:29 | 18 Dec 19:31 | – | 0.01166 |
| Screening of three tasks | 20261219 | 29 | 18 Dec 20:21 | 18 Dec 20:30 | – | 0.04815 |
| Pilot 2 | 20261219 | 70 | 18 Dec 21:30 | 18 Dec 21:50 | – | 0.12824 |
| Wave 1 screening | 20261219 | 40 | 19 Dec 23:19 | 19 Dec 23:30 | 17 | 0.05800 |
| Wave 1 comparison | 20261220 | 140 | 20 Dec 00:35 | 20 Dec 01:15 | 54 | 0.21806 |
| Wave 2 screening | 20261221 | 40 | 20 Dec 03:03 | 20 Dec 03:16 | 111 | 0.04281 |
| Wave 2 comparison | 20261222 | 280 | 20 Dec 03:17 | 20 Dec 04:53 | – | 0.32744 |
| Wave 3 screening | 20261223 | 60 | 20 Dec 06:25 | 20 Dec 06:43 | 180 | 0.07524 |
| Wave 3 comparison | 20261224 | 140 | 20 Dec 06:43 | 20 Dec 07:26 | – | 0.23362 |
| First follow-up, screening | 20261225 | 30 | 21 Dec 11:47 | 21 Dec 11:57 | 65 | 0.02929 |
| First follow-up, comparison | 20261226 | 70 | 21 Dec 11:58 | 21 Dec 12:18 | – | 0.08033 |
| Second follow-up, screening | 20261227 | 150 | 21 Dec 13:53 | 21 Dec 14:46 | 12 | 0.23275 |
| Second follow-up, original run | 20261228 | 531 | 21 Dec 14:47 | 21 Dec 17:57 | – | 0.76995 |
| Second follow-up, after the outage | 20261228 | 31 | 21 Dec 18:14 | 21 Dec 18:33 | – | 0.03097 |
| Second follow-up, after the pause | 20261228 | 69 | 21 Dec 20:00 | 21 Dec 20:42 | – | 0.10991 |

One screening trial failed during setup and has no start time. The 531 results of the original run include one trial that the Docker outage stopped without an outcome. The Sanity trial interrupted by the pause left no result file and no cost record, and it ran again after the pause. The scored comparison therefore has 530 + 31 + 69 = 630 outcomes.

## Appendix E. Supplementary material

| Supplement | Content | File in the repository |
|---|---|---|
| S1 | Screening of the three early tasks | `docs/screening.md` |
| S2 | Plan of pilot 2 | `docs/pilot-2.md` |
| S3 | Wave 1: screening, protocol, results | `docs/four-screening.md`, `docs/pair-protocol.md`, `docs/pair-results.md` |
| S4 | Wave 2: protocol, results | `docs/language-protocol.md`, `docs/language-results.md` |
| S5 | Wave 3: protocol, results | `docs/equivalence-protocol.md`, `docs/equivalence-results.md` |
| S6 | First follow-up: protocol, results | `docs/upstream-protocol.md`, `docs/upstream-results.md` |
| S7 | Second follow-up: protocol, commands, results, route reviews | `docs/fifteen-protocol.md`, `docs/fifteen-commands.md`, `docs/fifteen-results.md`, `docs/extra-*.md` |
| S8 | Literature search | `docs/literature-update.md` |
| S9 | Candidate rules | `docs/external-candidates.md` |
| S10 | Recorder audit and version queries | `docs/recorder-audit.md`, `docs/probe-sensitivity.md` |
| S11 | Report audit | `docs/claims-audit.md` |
| S12 | Threats to validity in detail | `docs/threats.md`, `docs/blocking.md` |
| S13 | Cross-wave synthesis | `docs/synthesis.md` |
