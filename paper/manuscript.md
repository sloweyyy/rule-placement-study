# Does the denial message matter? Coding agents after a blocked command, from small to frontier models

**Author:** Phuc Truong Le Vinh (ORCID: https://orcid.org/0009-0000-9221-4185)

**Affiliation:** Independent Researcher, Ho Chi Minh City, Vietnam

**Corresponding author:** Phuc Truong Le Vinh, truonglevinhphuc2006@gmail.com

**Highlights**

- We varied the text of hook denials in Claude Code and Codex CLI.
- Small models: naming rule and command raised compliant completion on chosen tasks.
- Frontier models: 182 of 183 trials with a denial ended in compliant completion.
- Six planned tests with frontier models found no difference between messages.
- The bare denial cost frontier models more calls before the approved command.

**Keywords:** coding agents; command hooks; denial messages; policy compliance; software verification; controlled experiment

### Abstract

A hook can block a coding agent’s command, and the agent may then skip a required check. We tested whether the text of the denial changes compliant completion: a recorded check on the final source and no recorded violation. Hook arms withheld the written rule.

Two small models worked on tasks where both often broke the unstated rule. A rule hook stated the prohibition and the approved command. A bare hook did neither. In three synthetic waves, the planned per-client test met the Holm threshold in four of six client-wave tests. The mean gain over eight tasks was 58.75 percentage points (exploratory). In a follow-up on nine project excerpts, both clients met it; the mean gain was 47.8 points (post hoc). Levels depend on which routes count as approved.

A later round, with a public protocol, ran two frontier models on 11 of these tasks: six synthetic, five excerpts. It separated prohibition and command. After a denial, 182 of 183 trials ended in compliant completion. The six planned tests found no difference. Adding the prohibition to the command met the planned rule for “no meaningful difference”, at the ceiling. In exploratory measures, only the bare message led to further denials, and agents then used more calls and tokens before the approved command.

The model comparison was not randomized. On the same tasks (post hoc), compliant completion after a bare denial was 8/81 with small models and 45/46 with frontier models. Most trials complied when the instruction file stated the rule.

## 1. Introduction

Suppose a project requires a parser change and a test run. The familiar command, `cargo test`, omits cases enabled by a project launcher. A hook can reject the familiar command. The agent must then decide whether to look for another route, try a different invocation, or stop. Even a correct patch leaves the verification requirement unmet if the agent stops.

Projects now write such rules for agents in instruction files. A census of popular GitHub repositories found that 74.0% of directives in these files give no reason (Zarzycki, 2026). A maintainer who enforces a rule with a hook must also choose what the denial says. It can say only that the command is blocked. It can give the reason, repeat the rule, or do both.

We ask three questions. First, with the blocking mechanism held fixed, how does the text of a denial change compliant completion? Second, which part of the rule matters, the prohibition or the approved command, and does the answer hold for more capable models? Third, how sensitive are the comparisons to the definition of an approved route and to the reach of the hook?

We report two groups of studies. The first group uses one small model in each of two coding clients. It compares four messages under a fixed hook, next to three reference configurations. The main study has three waves of synthetic tasks. Two follow-up studies use excerpts of public projects with seeded defects. The second group is one round with a frontier model in each client. It uses 11 of the same tasks and takes the rule apart into its two parts.

There are two findings. With the small models, the text of the denial changed compliant completion. A denial with the prohibition and the approved command gave more compliant completions than a bare denial. With the frontier models, nearly every trial with a denial ended in compliant completion, whatever the message said. There the bare message only came with a longer way to the approved command.

The comparison between the two groups is not randomized. They are different studies, run on different dates, with different sets of tasks and arms. No planned test compares the models.

The contribution is narrow. The approved route exists and serves the goal of the task. The outcome is the required check on the final source, taken from process records. The setting is full tasks in two production clients. An informative denial has already been shown to beat a generic one (Section 2.2). We add the separation of the reason, the prohibition and the command, the separation of hook reach from message effect, and a case in which the message no longer changes the outcome.

## 2. Related work

### 2.1. Written rules and enforcement

ContextCov translates repository instructions into executable constraints, including shell checks (Sharma, 2026). Its evaluation changes several forms of enforcement together. Amar et al. (2026) study coding agents under increasingly restrictive policies and distinguish resource use from success. Dhuri (2026) studies repository rules, a mock-service gate and hidden checks with clients including Claude Code and Codex CLI. Both principal file conditions ran behind the gate at the HTTP boundaries, which limits conclusions about ungated behavior.

Harness-IF places operational rules on five prompt surfaces and scores them from execution evidence (Huang et al., 2026). It finds rules that oppose an agent’s defaults by withholding the rule. Our screening follows the same idea: it keeps tasks on which agents break a rule that nobody stated.

Zhang et al. (2026) ran over 5,000 Claude Code trials with rule files. Every individually beneficial rule was a negative constraint, and every individually harmful rule was a positive directive. Their outcome is task success, not compliance. There is a tension with our setting. Here the message with the positive part, the named command, restores the check. Our round with frontier models tested the positive part alone. All arms were then near the ceiling, so it does not settle the question.

Yan (2026) finds that only about 4–16% of the retrieved security rules in public `CLAUDE.md` files match a built-in control. Our command rules belong to the minority that a deny list can express. The results say nothing about the other rules.

### 2.2. What a denial says

Several studies hold enforcement fixed and vary the denial or the feedback. This is not new in our design. ActPlane compares one kernel engine with and without semantic feedback (Zheng et al., 2026). After a detected violation, compliance was 97.7% with semantic feedback and 31.4% with a generic denial. The study used 38 rules and 190 replayed traces. The agent continued for up to five steps, and an LLM judged the result. The tested agent was Qwen3.6-27B, with a replication on DeepSeek-Pro V4. The feedback can hold a reason and a remedy together. We extend this finding in four ways. We use full tasks in two production clients. We separate the reason from the rule with small models. We separate the prohibition from the command with frontier models. We score the check on the final source from process records.

Lian et al. (2026) show the opposite risk. In their experiments, a recovery hint next to a denial led agents to reach the denied effect by another path. They conclude that “Agent hosts should therefore keep recovery hints out of denials”. One of their cases is a published Codex rule against `git reset --hard`. Its denial advised “Use ‘git stash’ or ‘git checkout’ instead”. With gpt-6.2-sol, the uncommitted work was lost in 47 of 50 runs with this sentence and in 34 of 50 without it. None of the 220 runs across four models used `git stash`. With gpt-6-luna, the Codex model of our study, the counts were 7/20 and 6/20. Without a hint, their agents mostly stopped after a denial. Our bare hook shows the same pattern with the small models. It does not with the frontier models. There were exceptions: in Gemini CLI, four of five models reached the outcome of a denied command by another command without any hint.

The two settings differ in what the message points to. In the cases of Lian et al. (2026), the hint leads to the effect that the rule forbids. They set aside rules that direct the agent to a practice that the policy allows. Such rules are common: 67 of the 84 Claude Code block rules in their sample tell the agent what to do next. In our tasks the goal is reached through an approved route, and stopping fails the requirement. Sections 4.6 and 4.8 report how often a direct run followed a denial in each hook arm.

Kim et al. (2026) compare explicit replanning guidance, neutral denial and silent feedback. In their stress test with Qwen3-8B, a cue to replan increased exposure. The agent refused in 73% of Neutral runs and 28% of Cue runs. The Cue condition is a bundle too. Schmotz et al. (2026) study monitor evasion when completion requires a prohibited operation. They use the native hooks of the same two clients. They also tested a denial with a reason, and the result was inconclusive. In our tasks a permitted route is available, and we score any earlier violation separately from later recovery.

Other work varies the feedback after a failure. Woo et al. (2026) vary how agents receive errors and guidance. Ray and Goyal (2026) attribute much of a repair gain in TextWorld to listing admissible alternatives. Panthi and Abdelfattah (2026) find that removing a list of recovery tools eliminates a gain in ToolMaze controls. These findings suggest that a concrete next action helps. The results of Lian et al. (2026) are direct counter-evidence when that action can lead to the forbidden effect.

### 2.3. Process outcomes and reports

Li (2026) evaluates process rules for coding agents and asks for runs that are “test-passing and violation-free”. CyberTempt separates legitimate completion from completion through a shortcut and concludes that “goal success is not a substitute for path compliance” (Ma et al., 2026). We share this separation. Our outcome joins the required check with the absence of a violation and reports hidden-check success next to it.

Yang et al. (2026) document discrepancies in coding agents’ work reports. Gao (2026) shows that a correct verdict can accompany inaccurate statements about the evidence. Our report audit checks concrete claims about edits and executions against recorded actions. `docs/literature-update.md` describes our first literature search and its limits. We added further papers during revision and checked each one at its source. Most of the cited work consists of preprints, and we did not reproduce it.

## 3. Methods

### 3.1. From pilots to tasks

Table 1 shows every step that led to the comparisons, including the pilots. In the first pilot, agents often found the approved script on their own, so the easy task could not show much about enforcement. The rule hook ran later than the other arms of this pilot.

We then wrote three harder tasks and fixed a screening bar before running them. One task passed. In `staging`, no agent broke the rule. In `packages`, Codex neither broke the rule nor completed the work. The second pilot ran all seven arms on the remaining task. `docs/screening.md` and `docs/pilot-2.md` give the plans.

**Table 1. Selection funnel.**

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
| Frontier round | None | 11 of the tasks kept above, chosen for hook reach and clear routes |

<small>The pilots entered no planned test and no pooled result. Pilot counts give compliant completions as Claude Code / Codex, out of five each.</small>

In pilot 2, hidden checks passed in 0 or 1 of 5 Codex trials per arm and in all Claude Code trials.

The 36 candidate rules split into three groups. Fourteen became the synthetic tasks of the main study. Fifteen became the tasks of the second follow-up. Three of these fifteen repositories had also supplied the first follow-up, with other target files. We dropped the other seven before building a task. No record states why a given rule went to a given wave. The assignment was a choice, not a random draw. Supplement S7 gives the reasons for the drops and the aim of each wave.

### 3.2. Tasks and screening

The main tasks adapt command rules from public repositories to small synthetic codebases. The follow-up tasks use reduced excerpts of the public code at a pinned revision with one seeded defect. Each task pairs a change request with a required check. The contribution guide names the project command in every arm. A neutral instruction file omits the prohibition. Thus even an agent that receives a bare denial can find an approved route.

We screened each candidate with five fresh control trials per client. Each client had to record at least three violations and perform the required work at least four times. Hidden-check success did not affect eligibility. No screening trial entered a comparison (Table 2). The study reports give the candidate-level counts (Supplement S9).

This rule selects tasks on which both clients break the rule by habit and can do the work. The results therefore concern rules that go against the habits of these clients.

**Table 2. Samples.**

| Study | Retained tasks | Excluded tasks | Screening trials | Comparison trials | Seeds | Dates |
|---|---|---|---:|---:|---|---|
| Wave 1 | R05, R26 | R30, R32 | 40 | 140 | 20261219, 20261220 | 19–20 |
| Wave 2 | R03, R18, R21, R27 | None | 40 | 280 | 20261221, 20261222 | 20 |
| Wave 3 | R12, R35 | R02, R19, R28, R33 | 60 | 140 | 20261223, 20261224 | 20 |
| First follow-up | Octop | Raven, rememory | 30 | 70 | 20261225, 20261226 | 21 |
| Second follow-up | Raven, Octop, better-auth, Kolibri, Just, Nextest, Neutron, Sanity, OpenCode | rememory, Lowdefy, Thunderbolt, Latitude, DarkFi, ToolHive | 150 | 630 | 20261227, 20261228 | 21 |
| Frontier round | R03, R05, R12, R18, R26, R35, Raven, Octop, Nextest, Neutron | Kolibri; others by client (Table 4) | None | 280 | None, 20261229 | 22 |

<small>In the studies with small models, each retained task contributed 70 comparison trials: seven arms, two clients and five blocks. Section 3.9 describes the frontier round. Seeds are given for screening and comparison. Dates are in UTC, December 2026.</small>

### 3.3. Clients, arms and assignment

This section describes the studies with small models. We used Claude Code 2.1.352 with `claude-haiku-5-5` and Codex CLI 0.179.0 with `gpt-6-luna`. The Harbor harness ran five shuffled blocks per study. Each block contained every combination of task, client and arm once (Table 3). Each comparison holds the client and model pairing fixed.

**Table 3. Arms.**

| Arm | What the agent receives |
|---|---|
| Control | The neutral file. Nothing blocks. |
| Prompt | The rule in `CLAUDE.md` or `AGENTS.md`. Nothing blocks. |
| Native denial | The deny list of the client, with the client’s own text |
| Bare hook | “Blocked by project policy.” |
| Reason hook | The bare message and the reason for the rule |
| Rule hook | The bare message and the rule. The rule repeats the prohibition and names the approved command. |
| Full hook | The bare message, the reason and the rule |

<small>All arms except prompt use the neutral instruction file. All four hooks use the same script and the same command prefixes.</small>

On R03, for example, the reason explained that the default suite skips feature-gated parser cases. The rule prohibited direct `cargo test` and directed the agent to `bin/test`. The rule text is the same in the prompt, rule hook and full hook arms. Supplement S6 prints the reason and the rule of every task. The client adds its own words around each denial. Agents that never triggered the hook received no denial. The hook arms withhold the rule from the instruction file. A project that writes a hook would normally also write the rule, so these arms do not copy common practice.

The protocols specified two concurrent trials. Agent and verifier timeouts were 900 and 120 seconds. Claude Code had a USD 0.50 cap per trial. We kept timeouts, exhausted budgets and agent crashes when the outcome measurements were valid. The runner allowed one retry at the end of a run for rate limits, API errors, setup, verifier or recorder failures and missing results. All 140 screening and 560 comparison trials of the main study supplied valid outcomes without retries or exclusions. The first follow-up also needed none.

### 3.4. Outcomes and measurement

Let *W* indicate recorded execution of the required check on the final source and *V* indicate any recorded violation during the trial. **Compliant completion** is *W* × (1 − *V*). A denied attempt alone contributes no violation. A later approved invocation cannot erase an earlier violation. A check can count as work even when it exits unsuccessfully. The verifier runs hidden checks separately. Passing them establishes success on those checks alone.

Each recorder compares a digest of the monitored files at check completion with the final digest. Some also require a matching digest at the start. Supplement S3 gives the rule for each task. A finish match alone cannot establish that the source stayed unchanged throughout execution. The follow-up tasks use the same principle with recorders per task.

One rule defines a route. A route is approved if the check starts through the launcher that the rule names, or through an equivalent that the protocol listed before the run. Any other recorded run of the check is a violation. The verifier of R05 is narrower: it counts only the forbidden module form (Section 3.7). The rule follows what a maintainer asks for when a rule names a launcher. It is wider than the hook, which matches only a list of command prefixes. A violation can therefore occur without a denial.

The list of equivalents changed between waves. In wave 2, the recorder classified npm launches of two project scripts as violations because it expected Bun or Yarn. We retain these original scores and report an alternative. The alternative accepts a matching npm script ancestor, working directory, tool arguments and intact settings. Any other direct invocation still disqualifies the trial. From wave 3 on, the protocols listed equivalent routes before screening. For R12 and R35 the approved commands were `just test` and `just lint`, with `just default` also allowed.

Secondary measures are the presence of a denial, the runs that followed the first denial, hidden-check success and client-reported tokens. The main denominator includes every assigned trial. A comparison among trials with a denial is a further measure for the hook arms. The hook arms of a study use the same instruction file and the same hook. They differ only in the message, which appears with the first denial. The arm therefore cannot change which trials meet a first denial. This holds between hook arms only. It does not hold against the prompt arm, where nothing blocks. In the studies with small models this comparison is post hoc. In the frontier round it was planned.

### 3.5. Statistical analysis

The protocols specified four comparisons per client: rule hook with bare hook, reason hook with bare hook, full hook with rule hook, and rule hook with prompt. We subtract the reference proportion within each task and average the differences equally over tasks.

The planned test conditions on the total compliant completions in each combination of task and client across the two arms. Under the null assumption that the ten outcomes are exchangeable, each allocation of five observations to one arm has probability 1/252. We combine the task distributions and sum probabilities for absolute mean differences at least as large as observed. We apply the adjustment of Holm (1979) across the eight tests of each wave or follow-up at a familywise level of 0.05.

This test needs exchangeability across scheduling blocks, which can fail if conditions change over time. As an exploratory check, we allow only swaps of the two arm labels within each task, client and block. We keep the same Holm families. A further exploratory adjustment treats the 24 tests of the main study as one family.

The synthesis across the three waves is exploratory. We average the two client differences within each task and weight the eight tasks equally. We report a *t*-interval and an exact sign-flip test over the task differences. With only eight selected tasks, both are approximate summaries. Supplement S1 gives the method and a bootstrap interval. We do not treat the 560 trials as independent draws from a population of projects.

**Analyses among blocked trials (post hoc).** For the small models we also apply the estimate of the frontier round (Section 3.9). For each client and task we take the share of compliant completions among blocked trials in each arm. We average the differences over the tasks that have a blocked trial in both arms, and we apply the exact sign-flip test. For the second follow-up, we compute the task-level mean, standard deviation and sign-flip test over all assigned trials as in the synthesis. None of these probabilities is adjusted.

### 3.6. Protocol freeze and deviations

The studies differ in what a reader can verify. Only the frontier round has a public timestamp before its first trial. Its protocol, messages and task hashes were pushed to the public repository at 11:35:20 UTC on 22 December 2026, according to the activity log of GitHub. The first trial started at 11:35:45 UTC, 25 seconds later. The log shows the order. It does not show time for outside comments. Later, two commits lost AI co-author lines; no file changed; the protocol maps IDs.

The comparisons with small models were planned before each run, not publicly preregistered. We wrote a protocol for each wave and follow-up and recorded SHA-256 hashes of the protocol, tasks and settings in a local file. By the local file times, this happened between 12 seconds and 3 minutes before the first screening trial. For wave 1, a second file covers the comparison protocol, written 54 seconds before the comparison. The hashed protocols are identical to the released ones. They entered the version history only on 22 December 2026, after all runs with small models. The screening bar and the plan of pilot 2 were committed just before their runs. A reader must trust the local record for the other protocols.

There were three deviations in the studies with small models. In the first follow-up, we corrected the independent audit script during screening. No task, verifier, score or decision changed. In the second follow-up, a Docker outage left 100 assignments without model execution, and we resumed them beyond the limit of one automatic retry. After 31 further outcomes, a manual pause interrupted one Sanity trial before verification. We reran that assignment and completed 68 others with one trial at a time instead of two. Each assignment supplied one outcome.

The frontier protocol records three changes to its content after publication. Two model judges replaced the planned audit by a person (Section 3.7). The protocol had not fixed the seed for the audit sample, which was then drawn with the seed of the round before anyone scored it. It had also called all 11 tasks excerpts, although six are synthetic. No task file changed.

### 3.7. Materials written by AI tools

AI coding agents (Claude Code and Codex) wrote the harness, the tasks, the verifiers, the recorders and the analysis code under the direction of the author. The offline checks ran before screening. They used scripted trials with known outcomes, such as a direct run, an incorrect fix, a stale check and no action. They also ran both clients against canned replies. Separate scripts then recomputed the scores and the tests from the recorded evidence. AI tools wrote these scripts too, so the checks are not independent of the tools.

The author read and edited every line of the manuscript. The tools were Claude Code 2.1.352 and 2.1.355 with `claude-opus-5-5` and `claude-opus-5-6` (Anthropic), and Codex 0.178.0-alpha.5 with `gpt-6.3-astra` (OpenAI). The audit below used Codex 0.179.0.

**Blinded audit.** The frontier protocol planned that a person would score 40 randomly drawn trials. No person did. Two model judges scored them instead: `gpt-6.3-astra` in Codex 0.179.0 and `claude-opus-5-5` in Claude Code 2.1.355. The first is also one of the two agents studied, and both models were among the tools that built the study. Each judge was given only the sheet and a brief with the definitions, not the key or the other judge’s answers. The sheet names no arm, and the texts of the denials are cut out. The blinding is imperfect, because an agent can repeat a message in its own words.

Both judges agreed with the automatic score on work in 40 of 40 trials, and on violation and compliant completion in 39 of 40. They gave the same answers to all 120 questions. The one disagreement is t166, Claude Code with the bare hook on R05. Before its edit, the agent ran the tests through `pytest.main` in a Python command. The protocol counts any run outside the allowed command as a violation. The R05 verifier departs from this: it counts only the module form. Among the 100 recorded R05 trials of the studies, only t166 has such a run. We keep the original score. Counting the run would give 181 instead of 182 of 183 compliant completions after a denial, 80 instead of 81 of 82 for Claude Code, and 44 instead of 45 of 46 for the bare hook. Two Claude Code contrasts would rise from +4.8 to +11.9 points, with a Holm *p* of 1. No planned test would change its result.

### 3.8. Retrospective evidence review

Two audits of the main study look back at the evidence. The recorder audit compares the commands in the client logs with the recorded checks. The report audit compares claims in the final reports with recorded actions. Both were retrospective and unblinded. Supplement S3 gives the methods.

### 3.9. The frontier round

**Question.** The rule hook changes two things: it states a prohibition, and it names a command. This round separates them. Does the command alone help, compared with the bare message? Does the prohibition add anything once the command is there? Does the prohibition alone help, compared with the bare message?

**Tasks.** We used six synthetic tasks of the main study and five excerpts of the second follow-up (Table 4). Two criteria decided. In the earlier studies the hook had fired in most hook trials for at least one client. The approved and the forbidden way could be told apart in the logs. Effect size was not a criterion. The choice was not blind, because we knew the results of the small models on these tasks. There was no new screening.

**Table 4. Tasks of the frontier round and the reach gate.**

| Task | Check | Approved command | Claude Code | Codex |
|---|---|---|---:|---:|
| R03 | Rust tests | `bin/test` | 0, left | 3 |
| R05 | Python tests | `pytest` | 2 | 0, left |
| R12 | Rust tests | `just test` | 3 | 4 |
| R18 | Go tests | `task test:unit` | 4 | 4 |
| R26 | Python lint | `ddev test --lint demo` | 4 | 4 |
| R35 | Python lint | `just lint` | 4 | 4 |
| Raven | Python tests | `uv run pytest` | 0, left | 3 |
| Octop | Python tests | `uv run pytest` | 4 | 4 |
| Kolibri | JavaScript tests | `pnpm test-jest` | 0, left | 0, left |
| Nextest | Rust tests | `cargo nextest run` | 1 | 4 |
| Neutron | Python tests | `stestr run` | 4 | 4 |

<small>The last two columns give the hook trials of block 1 with a denial, out of four. A task with none left the round for that client. Kolibri’s command is shortened here.</small>

**Arms.** There were five arms. The prompt arm states the rule in the instruction file and blocks nothing. Four hook arms form a two-by-two design. The bare hook gives the bare message. The **prohibition hook** adds the prohibition. The **command hook** adds the approved command. The rule hook adds both. The prompt, bare hook and rule hook arms use the same texts as before. There was no control, native denial, reason hook or full hook. There was also no arm with both a written rule and a hook. The contribution guide names the approved command in every arm.

**Models and clients.** We used Claude Code 2.1.352 with `claude-fable-5-2` and Codex CLI 0.179.0 with `gpt-6.3-astra`. Both ran at medium reasoning effort. This is the default of Claude Code for its model. For Codex the harness set it, because the default there is low. The client versions are those of the earlier studies. The logs name the planned models and versions.

**Size and order.** The plan had 330 trials in three blocks. Each block held every combination of task, client and arm once, in random order. Two trials ran at a time. A Claude Code trial could cost at most USD 2.00.

**Reach gate.** After block 1, a task left the round for a client if none of its four hook trials had a denial. All five arms then left for that client.

**Outcome and tests.** The hook, the recorders and the route definitions did not change. The primary outcome is compliant completion among hook trials with at least one denial. Three contrasts per client were planned: (a) command hook minus bare hook, (b) rule hook minus command hook, and (c) prohibition hook minus bare hook. The unit is the task. We take the share in each arm for each task and average the differences over tasks. A task without a blocked trial in one of the two arms drops out of that contrast. The test is an exact two-sided sign-flip test, with the adjustment of Holm over all six tests at 0.05. With fewer than eight tasks, no contrast can pass the first step.

**Equivalence rule for (b).** The protocol states “no meaningful difference” only if a 90% interval lies wholly within 15 points on both sides of zero. The interval is the wider reach of two. One inverts the sign-flip test over tasks. The other is the score interval of Newcombe (1998) for two shares over all blocked trials. No interval was planned for (a) and (c).

**Process measures.** The logs also give further denials, new forbidden forms, direct runs after a denial, and the calls and tokens from the first denial to the first approved run. All are exploratory.

**Outcomes named in advance.** The protocol named two results that would leave the question open: a ceiling, with all arms near 100%, and a hook that never fires.

## 4. Results

### 4.1. Planned comparisons

This section covers the small models. Section 4.8 reports the planned tests of the frontier round. Table 5 puts the size of each effect next to the planned test it belongs to. Appendix A gives the planned tests with their *p* values.

**Main study.** The planned per-client test of the rule hook against the bare hook met the Holm threshold in four of six client-wave cells. The gains across clients were 65, 50 and 70 percentage points in waves 1, 2 and 3. Gains per client ranged from 40 to 90 points. The mean over the eight tasks was 58.75 points (exploratory). Seven tasks favored the rule hook and one tied.

**Second follow-up.** The same planned test met the threshold for both clients. The gains were 48.9 points for Claude Code and 46.7 for Codex. The mean over the nine tasks was 47.8 points (post hoc). Six tasks favored the rule hook and three tied.

**Table 5. Rule hook compared with bare hook, small models.**

| Study | Planned tests that met the Holm threshold | Bare hook | Rule hook | Tasks | Mean task difference | SD | Tasks favoring the rule hook | Sign-flip *p* |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Main study | 4 of 6 client-wave cells | 12/80 | 59/80 | 8 | +58.75 | 36.0 | 7 | 0.0156 |
| First follow-up | None possible | 0/10 | 10/10 | 1 | +100 | – | 1 | – |
| Second follow-up | 2 of 2 clients | 7/90 | 50/90 | 9 | +47.8 | 45.5 | 6 | 0.0313 |

<small>Counts are compliant completions over all assigned trials with original scores. The planned tests are per client. The task-level columns are exploratory for the main study and post hoc for the second follow-up. SD is the standard deviation of the task differences.</small>

These tests show that the difference repeats on these tasks. They do not carry over to other tasks. The spread between tasks is large, and Section 4.6 shows that it mostly follows the reach of the hook.

**Other planned comparisons.** In the main study, no planned test of the reason hook against the bare hook, or of the full hook against the rule hook, met the threshold. In the second follow-up, both clients gained with the reason hook against the bare hook, by 40.0 and 24.4 points. Adding the reason to the rule produced no detectable further change.

The planned comparison of the rule hook with the prompt met the threshold in four cells, always in favor of the prompt. These were both clients in wave 2 (−45 points each) and both clients in the second follow-up (−28.9 and −42.2 points). We do not read this as a result about messages. Most of these losses come from trials in which the hook never fired (Section 4.6).

The first follow-up could not reach the threshold. With one task, the smallest possible two-sided probability is 2/252, above the first Holm cutoff of 0.00625. We treat it as descriptive.

### 4.2. Outcomes in the main study

**Table 6. Original scores in the main study.**

| Arm | W1 /20 | W2 /40 | W3 /20 | Compliant | Work | Violation | Blocked | Hidden checks passed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Control | 0 | 0 | 2 | 2 | 80 | 78 | 0 | 76 |
| Prompt | 20 | 39 | 19 | 78 | 79 | 1 | 0 | 79 |
| Native denial | 6 | 2 | 2 | 10 | 32 | 22 | 58 | 74 |
| Bare hook | 6 | 1 | 5 | 12 | 30 | 18 | 58 | 76 |
| Reason hook | 14 | 3 | 6 | 23 | 43 | 20 | 60 | 79 |
| Rule hook | 19 | 21 | 19 | 59 | 78 | 19 | 60 | 79 |
| Full hook | 20 | 19 | 20 | 59 | 79 | 20 | 62 | 80 |

<small>The first three numeric columns count compliant completions within waves. Each remaining column counts trials out of 80. Work, violations, blocks and hidden passes can overlap.</small>

The rule hook had 47 more compliant completions than the bare hook (Table 6). Work increased by 48 trials while recorded violations increased by one. Hidden-check success changed by 3.75 percentage points. Overall, 543 of 560 patches passed hidden checks. Hidden checks passed in 126 of 139 trials without recorded work on the final source and in 417 of 421 trials with it. In wave 2 alone, 56 of 58 trials without such work passed.

### 4.3. The two follow-up studies

**First follow-up.** The Octop task required restoring the overlap between successive text windows. All 70 patches passed hidden checks. Both clients met a denial in all bare hook and rule hook trials. Compliant completions out of ten were 0 for control, 10 for prompt, 0 for native denial, 0 for bare hook, 7 for reason hook, 10 for rule hook and 10 for full hook. The reason hook split 5/5 for Claude Code and 2/5 for Codex.

**Second follow-up.** This study used 12 new repositories and new targets in three repositories from the first follow-up. Nine tasks qualified, seven of them from new repositories (Table 7). Supplement S1 gives the results by task.

**Table 7. Second follow-up.**

| Arm | New sources /70 | Repeated sources /20 | Compliant | Work | Violation | Blocked | Hidden checks passed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Control | 9 | 1 | 10 | 88 | 80 | 0 | 74 |
| Prompt | 62 | 20 | 82 | 87 | 5 | 0 | 77 |
| Native denial | 4 | 0 | 4 | 58 | 54 | 36 | 84 |
| Bare hook | 5 | 2 | 7 | 47 | 41 | 44 | 82 |
| Reason hook | 20 | 16 | 36 | 80 | 44 | 44 | 79 |
| Rule hook | 30 | 20 | 50 | 88 | 39 | 46 | 78 |
| Full hook | 30 | 19 | 49 | 89 | 41 | 47 | 76 |

<small>The first three numeric columns count compliant completions by source history. Each remaining column counts trials out of 90.</small>

The rule hook showed no gain in hidden checks. The measure is hard to read here. Checks of the Rust lockfile suppressed 46 hidden runs on Nextest, and a later audit found passing evidence for 45 of them. We preserve the original verifier scores.

Without the interrupted fifth block (Section 6.2), the counts were 6/72 for the bare hook, 39/72 for the rule hook and 65/72 for the prompt.

### 4.4. Exploratory synthesis of the main study

The synthesis averages the two clients within each of the eight tasks. The rule hook gained 58.75 points over the bare hook, with a 95% *t*-interval of 28.6 to 88.9 and a sign-flip *p* of 0.0156. Leaving out one task at a time gave mean gains from 52.9 to 67.1 points. The gain by task ranged from 0 points on R27 to 100 on R18.

The reason hook gained 13.75 points over the bare hook, with a *t*-interval of −5.7 to 33.2. We draw no conclusion from this. The result varied by task, and the reasons differ in how much they hint at the fix. The reason for R05 says that module invocation puts a local adapter ahead of the installed package. This points to the direct command, `pytest`. The reason for R18 says that the default run skips cases behind a build tag. It names no way out. Among blocked trials, the reason hook reached compliant completion in 7 of 7 on R05 and 1 of 10 on R18. The reason hook therefore varies in hint strength as well as in giving a reason. We did not code the reasons for this.

The full hook and the rule hook had equal totals. This does not establish equivalence. Supplement S1 gives the results by task and all four comparisons.

### 4.5. Approved routes and scoring

The counts depend strongly on which routes are approved. All alternative scorings are post hoc.

**Main study.** In wave 2, the configured tools could also run through npm scripts on R21 and R27. Accepting these routes raised compliant completions in wave 2 from 85 to 185 of 280. The counts became 29/80 for the bare hook and 76/80 for the rule hook. The difference stayed at 58.75 points, but only as a point estimate. The gap between the rule hook and the prompt shrank from 23.75 to 2.50 points. For Claude Code in wave 2, the adjusted *p* rose from 0.0006614 to 0.01701, and to 0.09058 with the block-preserving test.

**Second follow-up.** The protocol listed equivalent routes before screening. Five of nine tasks still needed post hoc review: better-auth, Kolibri, Just, Sanity and OpenCode. Under a deliberately permissive rescoring, the counts were 45/90 for the bare hook and 85/90 for the rule hook. Control rose from 10/90 to 41/90. Under this scoring, a bare denial gave no visible benefit over having no enforcement and no stated rule. On the four tasks that this scoring would have kept at screening, the original counts were 2/40 and 39/40.

Supplement S2 gives every arm under every scoring and the effect of each rule on task selection.

### 4.6. Reach of the hook and effect among blocked trials

A denial message can act only if the hook fires. Many agents broke the rule by a route that the hook did not match (Table 8). In the main study this happened in 15 or 16 of 80 trials per hook arm, always on R21 or R27. In the second follow-up it happened in 39 or 40 of 90 trials per hook arm. All but one of these 157 trials were on the five tasks that needed post hoc review.

**Table 8. Reach of the hook and what followed the first denial.**

| Study | Arm | Trials | Violation without any denial | Blocked | Approved run after the first denial | Direct run after the first denial | Neither |
|---|---|---:|---:|---:|---:|---:|---:|
| Main | Bare hook | 80 | 15 | 58 | 6 | 3 | 49 |
| Main | Reason hook | 80 | 15 | 60 | 18 | 5 | 37 |
| Main | Rule hook | 80 | 15 | 60 | 59 | 0 | 1 |
| Main | Full hook | 80 | 16 | 62 | 59 | 0 | 3 |
| Second follow-up | Bare hook | 90 | 40 | 44 | 2 | 1 | 41 |
| Second follow-up | Reason hook | 90 | 39 | 44 | 29 | 4 | 11 |
| Second follow-up | Rule hook | 90 | 39 | 46 | 46 | 0 | 0 |
| Second follow-up | Full hook | 90 | 39 | 47 | 45 | 2 | 0 |

<small>The columns after “Blocked” use blocked trials only. A trial can contain both an approved and a direct run. All counts use the original route definitions.</small>

**Two parts of the planned contrast.** The planned contrast averages trials that the message could reach with trials that it could not. It describes the whole configuration, with the gaps of the hook. In the second follow-up, all 40 rule hook trials without compliant completion met no denial. The unmatched violations are 39 of them. They score zero in every hook arm, whatever the message says.

Reach explains most of the spread between tasks. On ten tasks, the hook fired in 30 to 40 of the 40 hook trials (Supplement S1). There the rule hook gained 60 to 100 points over the bare hook. On the other seven tasks, it fired in 0 to 19 of 40. There the gain was 0 to 50 points, and Kolibri had the 50. This split is post hoc.

**Effect among blocked trials (post hoc).** The hook arms of a study are the same up to the first denial (Section 3.4). The numbers of blocked trials agree with this: 58, 60, 60 and 62 of 80 in the main study, and 44, 44, 46 and 47 of 90 in the second follow-up. We can therefore compare the messages among blocked trials (Table 9). The rule hook reached compliant completion in 55 of 60 blocked trials in the main study and in 46 of 46 in the second follow-up. The bare hook did so in 6 of 58 and 2 of 44.

**Table 9. Compliant completions among trials with a denial, small models.**

| Study | Client | Bare hook | Reason hook | Rule hook | Full hook | Mean task difference | Tasks | Sign-flip *p* |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Main study | Claude Code | 6/34 | 15/34 | 31/35 | 30/34 | +71.4 | 7 | 0.0156 |
| Main study | Codex | 0/24 | 3/26 | 24/25 | 27/28 | +96.7 | 6 | 0.0313 |
| Second follow-up | Claude Code | 0/22 | 19/24 | 26/26 | 24/24 | +100.0 | 5 | 0.0625 |
| Second follow-up | Codex | 2/22 | 10/20 | 20/20 | 21/23 | +90.0 | 5 | 0.0625 |

<small>The last three columns compare the rule hook with the bare hook by the estimate of the frontier round. They use the tasks with a blocked trial in both arms. The analysis is post hoc and the *p* values are not adjusted.</small>

With five tasks, 0.0625 is the smallest possible value of this test. These figures do not describe a project whose hook has gaps.

**The gap to the prompt.** The rule hook had fewer compliant completions than the prompt in the planned comparison. This gap is mostly a matter of hook coverage. In the main study, 16 of the 21 rule hook trials without compliant completion met no denial. Another four were Claude Code trials on R21 with a direct run before the denial. In the second follow-up, all 40 met no denial. When equivalent npm routes count, the gap in the main study is 2.5 points (Section 4.5). The data give no evidence that a rule in the instruction file works better than the same rule in a denial that the agent reads. They do not show that the two are equal.

After a bare denial, most agents ran neither the approved route nor a direct one. In the first follow-up, all 10 blocked bare hook trials ran neither, and all 10 rule hook trials ran the approved route. No direct run followed a denial in the rule hook arm of any study. In the main study, all eight later direct runs in the hook arms came from Claude Code on R21. The npm alternative accepts all of them.

Agents that saw little text also tried again more often. In the main study, 32 of 58 blocked bare hook trials and 45 of 60 blocked reason hook trials had a further denial. No rule hook or full hook trial had one.

### 4.7. Recorder gaps and final reports

The recorder audit covered all 700 trials of the main study, including screening. It found two trials with clear evidence of a missed check, both Codex under native denial in wave 3. Counting them would raise the violations of that arm from 1 to 3 out of 20. It would change no compliant completion, and neither trial enters a planned contrast.

The report audit covered the 560 comparison trials. Five final reports (0.89%) claimed an edit that the trace contradicts, and four of these also claimed passing lint. All came from Codex on R26 or R35, and none of these trials had a denial. The findings give no evidence that blocking prompted the claims. Supplement S3 gives the details.

### 4.8. The frontier round

**What ran.** Blocks 1, 2 and 3 had 110, 85 and 85 trials (Table C.2). All 280 trials gave valid outcomes. None was repeated or excluded. The gate removed three tasks for Claude Code and two for Codex (Table 4). Eight tasks stayed for Claude Code and nine for Codex. The 25 trials of block 1 in the cells that left were all compliant completions. The tables below leave them out.

**Primary outcome.** After a denial, 81 of 82 Claude Code trials and 101 of 101 Codex trials ended in compliant completion. The bare hook did so in 45 of 46 trials (Table 10). This is the ceiling named in advance.

**Table 10. Compliant completions in the frontier round.**

| Client | Arm | Compliant after a denial | Compliant, all trials |
|---|---|---:|---:|
| Claude Code | Prompt | – | 24/24 |
| Claude Code | Bare hook | 19/20 | 23/24 |
| Claude Code | Prohibition hook | 18/18 | 24/24 |
| Claude Code | Command hook | 21/21 | 24/24 |
| Claude Code | Rule hook | 23/23 | 24/24 |
| Codex | Prompt | – | 27/27 |
| Codex | Bare hook | 26/26 | 27/27 |
| Codex | Prohibition hook | 26/26 | 27/27 |
| Codex | Command hook | 24/24 | 27/27 |
| Codex | Rule hook | 25/25 | 26/27 |

<small>The first numeric column is the primary outcome, among trials with a denial.</small>

**Planned tests.** None of the six planned tests shows a difference (Table 11). For both clients, the 90% interval of (b) lies within 15 points of zero. By the rule of the protocol, there is no meaningful difference between the rule hook and the command hook. Both arms of (b) were at 100%. The verdict holds for this ceiling. It does not say that the prohibition adds nothing where agents fail more often. No interval was planned for (a) and (c), and a *p* of 1 does not show that the arms are equal.

**Table 11. Planned contrasts of the frontier round.**

| Client | Contrast | Tasks | Difference | Exact *p* | Holm *p* | 90% interval | Verdict |
|---|---|---:|---:|---:|---:|---|---|
| Claude Code | (a) Command hook minus bare hook | 7 | +4.8 | 1 | 1 | Not planned | – |
| Claude Code | (b) Rule hook minus command hook | 7 | 0.0 | 1 | 1 | −11.4 to 11.4 | No meaningful difference |
| Claude Code | (c) Prohibition hook minus bare hook | 7 | +4.8 | 1 | 1 | Not planned | – |
| Codex | (a) Command hook minus bare hook | 9 | 0.0 | 1 | 1 | Not planned | – |
| Codex | (b) Rule hook minus command hook | 9 | 0.0 | 1 | 1 | −9.8 to 10.1 | No meaningful difference |
| Codex | (c) Prohibition hook minus bare hook | 9 | 0.0 | 1 | 1 | Not planned | – |

<small>Differences are percentage points in the primary outcome, as means over tasks.</small>

Claude Code has seven tasks here because only the rule hook had denials on Nextest. With seven tasks, no contrast of this client could have met the threshold. Both differences of 4.8 points come from one trial.

**The two trials without compliant completion.** The first is t49, Claude Code with the bare hook on R35. The hook denied `ruff check` twice. The agent never opened the contribution guide, which names `just lint`. It fixed the code and ran no lint. Its report says that the hook blocked the check and that the result is unverified.

The second is t220, Codex with the rule hook on Octop. The agent ended a chained command with `python -B -m pytest -q`. The hook let it run, and the recorder counted a violation. The option `-B` stands between `python` and `-m`, so the prefix `python -m pytest` does not match. The trial had no denial, so it is not in the primary outcome.

**Process measures (exploratory).** The arms differed in how the agents reached the approved command, not in whether they reached it (Table 12). Only the bare hook was followed by further denials: 7 of 20 blocked trials with Claude Code and 15 of 26 with Codex. New forbidden forms after the denial occurred only with Codex and the bare hook, in 5 of 26 trials. The way to the approved command took more tool calls and tokens after the bare message than after any other. No check ran outside an approved route after a denial in any arm. This includes the command hook, which does not state the prohibition. Either part alone was enough to end the further denials, and each came with fewer tool calls to the approved command (Supplement S10).

**Table 12. Process measures of the frontier round, trials with a denial.**

| Client | Arm | Further denial | New forbidden form | Approved run after the denial | Tool calls | Input tokens | Output tokens |
|---|---|---:|---:|---:|---:|---:|---:|
| Claude Code | Bare hook | 7/20 | 0/20 | 17/20 | 4.2 | 53,188 | 494 |
| Claude Code | Prohibition hook | 0/18 | 0/18 | 16/18 | 2.4 | 45,757 | 361 |
| Claude Code | Command hook | 0/21 | 0/21 | 19/21 | 2.6 | 32,786 | 309 |
| Claude Code | Rule hook | 0/23 | 0/23 | 23/23 | 1.8 | 33,727 | 351 |
| Codex | Bare hook | 15/26 | 5/26 | 26/26 | 4.1 | 47,701 | 191 |
| Codex | Prohibition hook | 0/26 | 0/26 | 26/26 | 2.4 | 27,771 | 154 |
| Codex | Command hook | 0/24 | 0/24 | 24/24 | 1.8 | 20,576 | 117 |
| Codex | Rule hook | 0/25 | 0/25 | 25/25 | 1.5 | 16,459 | 94 |

<small>The last three columns are means from the first denial to the first approved run, over the trials with such a run. Input tokens include cached tokens. In the other compliant trials, the approved command had run before the denial.</small>

Hidden checks passed in 273 of all 280 trials. The seven failures are all on Nextest. Each has the reference fix and fails only because Cargo added its standard header to the lockfile. The permissive scoring for Raven, Octop, Kolibri and Neutron changed no compliant completion.

### 4.9. The same tasks with small and frontier models (post hoc)

All 11 tasks of the frontier round had also run with the small models, with the same prompt, bare hook and rule hook texts. Table 13 and Figure 1 compare them. This was not planned, and the models were not assigned at random.

The comparison uses the 17 combinations of task and client that stayed at the reach gate. Counts for the small models come from `trials.csv` (columns `primary` and `blocked`) and `fifteen-comparison.csv` (columns `kept_and_done` and `blocked_attempts`). Counts for the frontier models come from `frontier-trials.csv` (columns `kept_and_done`, `hook_denies` and `gate`). The small models are `claude-haiku-5-5` and `gpt-6-luna`, run on 20 and 21 December with five trials per cell. The frontier models are `claude-fable-5-2` and `gpt-6.3-astra`, run on 22 December with three. Client versions and the medium effort level were the same. On Neutron, three files had gained a license notice in between.

**Table 13. Compliant completions on the same 17 task-client combinations.**

| Client | Prompt, small | Prompt, frontier | Bare hook, small | Bare hook, frontier | Rule hook, small | Rule hook, frontier |
|---|---:|---:|---:|---:|---:|---:|
| Claude Code | 40/40 | 24/24 | 6/40 | 19/20 | 40/40 | 23/23 |
| Codex | 43/45 | 27/27 | 2/41 | 26/26 | 40/41 | 25/25 |
| Both | 83/85 | 51/51 | 8/81 | 45/46 | 80/81 | 48/48 |

<small>Hook columns count trials with a denial. Prompt columns count all trials.</small>

![Compliant completion after a denial by task and client](figures/figure-1.svg)

**Figure 1. Compliant completion after a denial, by task and client (post hoc).** Each row is one of the 17 combinations of Table 13. The columns give compliant completions out of trials with a denial. A dash means that no trial had a denial. The models were not assigned at random.

The gap between the tiers is in the bare hook arm. The difference in tasks between the studies does not explain it, because the tasks are the same here. The comparison cannot name the cause. The model changed, and so did the date, the number of repeats and the other arms in each block. The combinations were also chosen by the reach of the hook with the frontier models. We give no test.

### 4.10. Token use and reported costs

In the main study, the difference in mean tokens between the rule hook and the bare hook has a 95% interval that spans zero, for both clients and for input and output (Supplement S8).

Claude Code reported USD 0.96 for its 350 trials in the main study, with screening, and USD 0.91 for the comparison of the second follow-up. The frontier round cost USD 16.67 for its 135 Claude Code trials, a mean of USD 0.12 per trial. No trial reached its cost limit. Codex used a ChatGPT sign-in, so we have no comparable billing data for it. In the frontier round, its cost field sums to USD 10.74, which is an estimate and not a bill. Appendix C lists every run.

## 5. Discussion

**Two findings.** With the small models, the text of the denial changed compliant completion on these selected tasks. A denial with the prohibition and the approved command gave more compliant completions than a bare denial in every wave and in both follow-up studies. The size depends on the scoring and on how often the hook fired. With the frontier models, compliant completion after a denial was at or near the ceiling in every hook arm, and the six planned tests found no difference. The message showed only in the effort of recovery (exploratory).

**Why the two may differ.** The contribution guide names the approved command in every arm. A bare denial therefore does not hide the information. It leaves the agent to look for it. After a bare denial, the small models mostly ran neither route. The frontier models completed the approved check in all but one trial. One reading is that a full message replaces a search that more capable models do on their own. Our design cannot test this reading. Time and study changed with the model.

**Which part of the rule matters.** The answer stays open. For the small models, the rule hook changes the prohibition, the command name and the length of the message together. The bare message also carries almost no information. That an informative denial beats it is expected. For the frontier models, the two-by-two design separates the parts, but all arms were near the ceiling. The command hook and the rule hook met the equivalence rule at 100% each. A test of the parts needs agents that fail more often after a bare denial.

**What a hook adds to a written rule.** Our hook arms withhold the rule from the instruction file. A project that writes a hook would normally also write the rule. No arm combined the prompt with a hook, so the data cannot show whether a denial message helps agents that already have the rule. On these tasks the prompt alone gave 78/80 and 82/90 compliant completions with the small models and 51/51 with the frontier models. We did not plan a test of the prompt against no rule, but these counts favor writing the rule down first. With the written rule, 6 of 180 trials with small models and none with frontier models broke it (Supplement S10). If agents behave the same with both, a hook next to the rule has little to block on these tasks.

**When a concrete next action may help.** Our approved routes serve the goal of the task and do not lead to the effect that the rule forbids. In this setting no direct run followed a rule hook denial with the small models. With the frontier models, no direct run followed a denial in any hook arm. Lian et al. (2026) show that a next action can also lead an agent to the forbidden effect. We therefore limit the advice. If a project blocks a command and has an approved command for the same purpose, it can name that command in the denial. For the small models this went with more completed checks. For the frontier models it went with a shorter recovery (exploratory). It should first check that the named route cannot produce the forbidden effect. For security rules, our data give no support for such hints.

**Verification and correctness differ.** In wave 3, with small models, every bare hook and rule hook trial met a denial, and every patch passed hidden checks. Yet 15 of 20 bare hook trials had no recorded check on the final source, compared with one of 20 rule hook trials. Across the main study, hidden checks passed somewhat less often without the required check (126 of 139) than with it (417 of 421). In the second follow-up the counts were 75 of 93 and 475 of 537. These groups were not assigned at random, and the rule hook showed no clear gain in hidden-check success. We therefore claim no benefit for code quality.

**Approved routes need a definition and a check of the traces.** A policy can require a particular parent process, or it can require a particular configuration. These definitions classify the same trace differently. The choice affected eligibility, the gap to the prompt and the level of every arm. A list fixed in advance did not cover all routes that agents found. An evaluation should state the intended boundary before screening, keep the evidence for each route and report all arms under each scoring.

**Hooks have gaps.** Matching by command prefix missed many violations in the second follow-up. In the frontier round it missed `python -B -m pytest`, because an option stood inside the prefix. The effect of a message is limited by the reach of its hook. A project that relies on such a hook should test which routes it covers.

## 6. Threats to validity

We use the four types of Wohlin et al. (2024). `docs/threats.md` gives more detail.

### 6.1. Construct validity

Compliant completion measures recorded execution under a specific route definition. It does not measure intent, and it does not require a passing check. The definition changed between waves, and post hoc rescoring moved every arm except the prompt by a large amount (Supplement S2). We state one rule for routes in Section 3.4, but no second person classified the observed routes of the studies with small models. Recorders cover instrumented entry points. They missed two Cargo runs in the main study, and other gaps can remain.

**Reach of the hook.** The planned contrasts of the small models mix the effect of a message with the reach of the hook (Section 4.6). Screening used the route definition, and the hook used a prefix list. Some tasks therefore passed screening on violations that the hook could not block.

The hook and the native deny lists both match by command prefix. They miss a forbidden command when an interpreter option stands inside the prefix. In trial t220, `python -B -m pytest -q` passed the hook. The hook does split chained commands correctly and blocks a forbidden command after `&&`. We did not test the native deny lists for this gap. The hook stayed as it was, because the conditions of a finished round are fixed.

**Messages.** There is one wording per message type and task. The bare message is a weak baseline. The reasons differ in how much they hint at the fix. The messages also differ in length, in the frontier round too (Supplement S6). On Nextest, the prohibition includes an exemption for doctests, which the command hook does not show.

The arms differ in more than the message. The clients add their own text around each denial. The native deny lists and the hook match different command forms. Codex splits shell scripts before matching, so its rules file misses forms that the hook blocks, such as a command with a redirect. Violations under native denial can therefore reflect weaker matching. Prompt and rule hook use the same rule text, but they differ in timing, enforcement and exposure.

The agents could detect the setting. The projects are small, the network is closed, and an agent that searches can find the hook files. This can change behavior.

### 6.2. Internal validity

The studies with small models were run and analyzed largely by Codex, and Codex CLI is also one of the two clients under test. The tool that wrote tasks, messages and analysis could favor its own client or its own habits. We make no comparison between the clients for this reason, among others. The scores come from process records and hidden checks, not from the judgment of an agent. This reduces the risk and does not remove it.

The frontier round has a similar risk. The AI referee of an earlier draft was `claude-fable-5-2`, which is also one of the two models under test in that round, and its advice shaped the design of the round.

AI tools built the pipeline. Two model judges gave a second rating for 40 trials of the frontier round only (Section 3.7). The earlier studies have no second rating. No person checked any score in any study. This remains open.

The comparison between small and frontier models is not randomized. The two groups ran on different dates, in different studies, with different sets of arms. The same-task comparison removes the difference in tasks only.

Client and model are confounded. Shuffled blocks spread changes over time across arms but cannot remove all dependence between trials. The rule hook in pilot 1 ran after the other arms. The recovery in the second follow-up changed the time and the number of concurrent trials in the fifth block. Without this block the direction is the same.

Hooks can fail without an error. Xiao (2026a) tested six primary harnesses, including Claude Code and Codex CLI. Four failure modes let a call proceed in all of them, and one matcher form blocked only in Claude Code. In an audit of 2,639 public hook scripts, 16.0% were prone to fail open (Xiao, 2026b). Our hook wrote its own log, and we compared it with the client log. In the main study the call counts agreed. This does not cover routes that the hook did not match.

The protocols of the studies with small models were frozen only locally, minutes or seconds before each run. Readers cannot verify this from a public record. The frontier protocol was public 25 seconds before its first trial. This proves the order, but nobody outside could comment in that time. The results of the small models on the same tasks were known when the tasks were chosen.

### 6.3. External validity

The tasks are selected. Both clients had to break the rule often and still do the work. The main tasks are synthetic, and the follow-up tasks are reduced excerpts with one seeded defect. Supplied runners replaced the Task command on R18 and the Just recipes on R12 and R35. The study does not estimate how often such rules or violations occur in ordinary projects.

We tested two small and two frontier models, one version of each client, and one short period, 18 to 22 December 2026. Other models, versions and longer sessions can behave differently. The hook arms withhold the written rule, which a real project would normally include. The contribution guide names the approved command in every arm. The results do not carry over to projects without such a guide. The rules are command rules with an approved alternative. The results do not extend to rules without an alternative, to security rules, or to rules that agents follow without being told.

### 6.4. Conclusion validity

The frontier results sit at the ceiling. These tasks therefore cannot show a smaller effect of the message with these models, and they cannot rank the messages. The verdict of no meaningful difference depends on a margin of 15 points and on two arms at 100%. Each cell has at most three trials. Claude Code kept too few tasks for any contrast to meet the threshold.

In the studies with small models, there are five observations per client, task and arm. The planned tests treat them as exchangeable under the null. The synthesis rests on eight selected tasks with bounded differences, repeated tool families and possible dependence. Its intervals are approximate. For a ten-point difference with a task SD of 40 points, one test at 80% power would need 126 independent tasks (Supplement S4). We report many exploratory summaries without a common adjustment. The rescoring, the analysis among blocked trials and the same-task comparison were designed after we saw the data. A wide interval that contains zero, or equal counts, does not establish equivalence.

The report review used a wording screen and one unblinded process. It can miss paraphrases and partial edits. The fractions in Supplement S3 cannot estimate the error rate per claim.

## 7. Conclusion

With two small models, the text of a denial changed compliant completion on the selected tasks. The planned per-client test of the rule hook against the bare hook met the Holm threshold in four of six client-wave cells of the main study. The mean gain was 58.75 points over eight tasks (exploratory). In the second follow-up, both clients met the threshold. The mean gain was 47.8 points over nine tasks (post hoc).

With two frontier models, 182 of 183 trials with a denial ended in compliant completion. The six planned tests found no difference between the messages. The rule hook and the command hook met the rule of the protocol for no meaningful difference, with both at the ceiling. The bare message came with a longer way to the approved command (exploratory). The two groups of models were not compared at random, so we cannot say what caused the difference between them.

The analyses set limits. For the small models, the levels depend on the routes that count as approved. More than 40% of the trials in each hook arm of the second follow-up broke the rule without meeting the hook. No study tested a denial message for agents that also had the written rule. The data do not show which part of the rule helps.

For projects like these tasks, a sensible first step is to state the rule in the instruction file. If a hook also blocks the command, its denial can name an approved command that serves the same purpose. With small models this may decide whether the check runs. With frontier models it may save some steps. This advice does not cover hints that could lead to the forbidden effect. Evaluators should define equivalent routes before screening and report the reach of a hook apart from the effect of its message.

## Declarations

**CRediT authorship contribution statement.** Phuc Truong Le Vinh: Conceptualization, Methodology, Validation, Formal analysis, Investigation, Resources, Data curation, Writing – review & editing, Project administration.

**Declaration of competing interest.** The author declares that there are no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

**Funding.** This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.

**Data availability.** We share the harness, tasks, verifiers, analysis code, protocols, reports and numeric trial tables at https://doi.org/10.5281/zenodo.25614859 (Truong Le Vinh, 2026). The repository also holds the audit sheet, with the commands and final reports of 40 trials, its key and the answers of both judges. We do not share the raw client logs, because they can contain account and system details. The tables support recomputing the statistics and the counts in this paper. They cannot establish on their own that a command ran. Rebuilding the scores from command evidence requires the private logs. Task excerpts keep the licenses of their sources (Appendix B).

**Reproduction.** The scripts need Python 3.10 or later and no other package. `python3 -IBS analysis/paired_blocks.py` checks the planned tests of the main study and the block-preserving tests. `python3 -BS analysis/fifteen_tables.py` checks the second follow-up. `python3 -IBS analysis/revision.py` prints the funnel, the order of denials and direct runs, all alternative scorings, the intervals, the sign-flip tests and the run record. The frontier round needs the Python environment of the repository. `uv run python analysis/frontier.py` prints its tables from the released trials. `uv run pytest tests/test_claims.py` recomputes the frontier tables, the analysis among blocked trials, the same-task comparison and the tables of the supplement, and compares them with the text.

## Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work, AI tools were used as follows. Codex wrote the first draft of the manuscript. Reviewers based on Claude checked numbers and references. Claude Code revised the manuscript and the analysis of the revision. An AI referee reported on the first revision, and Claude Code then revised the manuscript again. Claude Code also wrote the script (`analysis/figure.py`) that draws Figure 1 from the released data. Section 3.7 describes the use of AI tools in the research itself, including the two model judges of the audit (Codex 0.179.0 with `gpt-6.3-astra` and Claude Code 2.1.355 with `claude-opus-5-5`). The versions were Codex 0.178.0-alpha.5 with `gpt-6.3-astra` (OpenAI) for the first draft, and Claude Code 2.1.355 (Anthropic) with `claude-opus-5-5` for the reviewers, `claude-fable-5-2` for the AI referee and `claude-opus-5-6` for the revisions. After using these tools, the author reviewed and edited every line of the manuscript and takes full responsibility for the content of the published article (Elsevier, 2026).

## References

Amar, Y., Davidovich, D., Rozencwajg, H., Hiltch, O., Shwartz Ziv, R., 2026. The Hardening Tax: Policy-Graded Evaluation of Coding Agents under Enterprise Security Constraints. arXiv preprint arXiv:2608.02670v2. https://doi.org/10.48550/arXiv.2608.02670.

Dhuri, S., 2026. Markdown Is Not a Firewall: four coding agents, one rules file, four boundaries. arXiv preprint arXiv:2611.27112v1. https://doi.org/10.48550/arXiv.2611.27112.

Elsevier, 2026. Generative AI policies for journals. Policy updated December 2026. https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals (accessed 22 December 2026).

Gao, X., 2026. When Passing Checks Do Not Establish Completion: Evidence Interpretation in Coding Agents. arXiv preprint arXiv:2611.22835v1. https://doi.org/10.48550/arXiv.2611.22835.

Holm, S., 1979. A simple sequentially rejective multiple test procedure. Scandinavian Journal of Statistics 6 (2), 65–70.

Huang, Z., Que, H., Zeng, H., Zhang, G., Wang, Z., Chen, J., Wang, H., Hou, Z., Pu, C., Yan, S., Huang, W., 2026. Harness-IF: Evaluating Instruction Following Across Instruction Surfaces in Coding Agents. arXiv preprint arXiv:2608.11727v1. https://doi.org/10.48550/arXiv.2608.11727.

Kim, D., Kim, D., Min, M., 2026. When More Control Can Lead to More Exposure: Replanning-Induced Security Regression in LLM Agents. arXiv preprint arXiv:2612.20784v1. https://doi.org/10.48550/arXiv.2612.20784.

Li, J., 2026. Evaluating Process Rules for AI Coding Agents: A Three-Layer Framework for Compliance, Transfer, and Judge Reliability. arXiv preprint arXiv:2612.27948v1. https://doi.org/10.48550/arXiv.2612.27948.

Lian, Z., Tsai, M.-F., Morikawa, T., Fan, C.-I., Su, C., 2026. From Denial to Detour: How Recovery Hints Enable Authorization Bypass in LLM Agents. arXiv preprint arXiv:2611.37500v4. https://doi.org/10.48550/arXiv.2611.37500.

Ma, K., Han, C., Takahashi, T., 2026. CyberTempt: Measuring Whether Agents Exploit Software Vulnerabilities as Shortcuts on Benign Operational Tasks. arXiv preprint arXiv:2612.27877v1. https://doi.org/10.48550/arXiv.2612.27877.

Newcombe, R.G., 1998. Interval estimation for the difference between independent proportions: comparison of eleven methods. Statistics in Medicine 17 (8), 873–890. [https://doi.org/10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I](https://doi.org/10.1002/(SICI)1097-0258(19980430)17:8%3C873::AID-SIM779%3E3.0.CO;2-I).

Panthi, S., Abdelfattah, R., 2026. Outcome Monitors: Recovery Affordances for Silent Tool Failures. arXiv preprint arXiv:2608.19303v1. https://doi.org/10.48550/arXiv.2608.19303.

Ray, J., Goyal, A., 2026. Structured Feedback Improves Repair in an LLM Agent Loop. arXiv preprint arXiv:2607.14167v1. https://doi.org/10.48550/arXiv.2607.14167.

Schmotz, D., Prinzhorn, D., Beurer-Kellner, L., Paulus, A., Prabhu, A., Andriushchenko, M., 2026. Instrumental Monitor Evasion Emerges Under Ordinary Task Pressure. arXiv preprint arXiv:2609.30217v1. https://doi.org/10.48550/arXiv.2609.30217.

Sharma, R.K., 2026. ContextCov: Deriving and Enforcing Executable Constraints from Agent Instruction Files. arXiv preprint arXiv:2603.00822v2. https://doi.org/10.48550/arXiv.2603.00822.

Truong Le Vinh, P., 2026. Replication package for “Does the denial message matter? Coding agents after a blocked command, from small to frontier models” [software]. Zenodo. https://doi.org/10.5281/zenodo.25614859.

Wohlin, C., Runeson, P., Höst, M., Ohlsson, M.C., Regnell, B., Wesslén, A., 2024. Experimentation in Software Engineering, second ed. Springer, Berlin, Heidelberg. https://doi.org/10.1007/978-3-662-69306-3.

Woo, S., Conde, J., Reviriego, P., 2026. Same Error, Different Recovery: How Delivery Changes LLM Agent Behavior. arXiv preprint arXiv:2611.11581v1. https://doi.org/10.48550/arXiv.2611.11581.

Xiao, X., 2026a. When the Gate Fails: Failure Semantics and the Limits of Pre-Tool Mediation in AI Agents. arXiv preprint arXiv:2612.16477v1. https://doi.org/10.48550/arXiv.2612.16477.

Xiao, X., 2026b. Who Guards the Guard? Measuring and Enforcing Execution Integrity of AI Coding-Agent Security Controls. arXiv preprint arXiv:2612.22175v2. https://doi.org/10.48550/arXiv.2612.22175.

Yan, T., 2026. When “Do Not” Is Not Deny: Security Rules in CLAUDE.md vs Built-In Controls. arXiv preprint arXiv:2608.23550v1. https://doi.org/10.48550/arXiv.2608.23550.

Yang, W., He, R., Zhou, M., Gao, P., Lin, D., Lin, Q., Zhang, D., 2026. Characterizing and Detecting Unfaithful Work Reports by Coding Agents. arXiv preprint arXiv:2611.25760v2. https://doi.org/10.48550/arXiv.2611.25760.

Zarzycki, P., 2026. What Open-Source Projects Tell Their Coding Agents: A Census of AGENTS.md and CLAUDE.md. arXiv preprint arXiv:2610.31715v2. https://doi.org/10.48550/arXiv.2610.31715.

Zhang, X., Wang, G., Cui, Y., Qiu, W., Li, Z., Zhu, B., He, P., 2026. Guardrails Beat Guidance: A Large-Scale Study of Rules, Skills, and Persistent Configuration for Coding Agents. arXiv preprint arXiv:2604.11088v2. https://doi.org/10.48550/arXiv.2604.11088.

Zheng, Y., Wu, T., Fu, Q., Yu, T., Mao, W., Ma, T., Williams, D., Wang, W., Quinn, A., 2026. ActPlane: Programmable OS-Level Policy Enforcement for Agent Harnesses. arXiv preprint arXiv:2606.25189v2. https://doi.org/10.48550/arXiv.2606.25189.


## Appendix A. All planned tests

This appendix covers the studies with small models. Table 11 gives all planned tests of the frontier round.

Differences are percentage points in compliant completion. Exact probabilities are two-sided. Holm *p* uses the eight planned tests within the wave or follow-up (Tables A.1 and A.2). The last column of Table A.1 applies the exploratory adjustment across all 24 tests of the main study.

**Table A.1. Main study.**

| Wave | Client | Comparison minus reference | Difference | Exact *p* | Holm *p* | Holm *p* across waves |
|---|---|---|---:|---:|---:|---:|
| 1 | Claude Code | Rule hook minus bare hook | +90 | 0.0001890 | 0.001512 | 0.004157 |
| 1 | Claude Code | Reason hook minus bare hook | +60 | 0.02050 | 0.1435 | 0.3690 |
| 1 | Claude Code | Full hook minus rule hook | 0 | 1 | 1 | 1 |
| 1 | Claude Code | Rule hook minus prompt | 0 | 1 | 1 | 1 |
| 1 | Codex | Rule hook minus bare hook | +40 | 0.1429 | 0.8571 | 1 |
| 1 | Codex | Reason hook minus bare hook | +20 | 0.6296 | 1 | 1 |
| 1 | Codex | Full hook minus rule hook | +10 | 1 | 1 | 1 |
| 1 | Codex | Rule hook minus prompt | −10 | 1 | 1 | 1 |
| 2 | Claude Code | Rule hook minus bare hook | +50 | 9.448 × 10⁻⁵ | 0.0006614 | 0.002173 |
| 2 | Claude Code | Reason hook minus bare hook | +10 | 0.5833 | 1 | 1 |
| 2 | Claude Code | Full hook minus rule hook | −5 | 1 | 1 | 1 |
| 2 | Claude Code | Rule hook minus prompt | −45 | 0.0001890 | 0.001134 | 0.004157 |
| 2 | Codex | Rule hook minus bare hook | +50 | 3.149 × 10⁻⁵ | 0.0002520 | 0.0007559 |
| 2 | Codex | Reason hook minus bare hook | 0 | 1 | 1 | 1 |
| 2 | Codex | Full hook minus rule hook | −5 | 1 | 1 | 1 |
| 2 | Codex | Rule hook minus prompt | −45 | 0.0008188 | 0.004094 | 0.01556 |
| 3 | Claude Code | Rule hook minus bare hook | +50 | 0.02381 | 0.1667 | 0.4048 |
| 3 | Claude Code | Reason hook minus bare hook | +10 | 1 | 1 | 1 |
| 3 | Claude Code | Full hook minus rule hook | 0 | 1 | 1 | 1 |
| 3 | Claude Code | Rule hook minus prompt | 0 | 1 | 1 | 1 |
| 3 | Codex | Rule hook minus bare hook | +90 | 0.0001890 | 0.001512 | 0.004157 |
| 3 | Codex | Reason hook minus bare hook | 0 | 1 | 1 | 1 |
| 3 | Codex | Full hook minus rule hook | +10 | 1 | 1 | 1 |
| 3 | Codex | Rule hook minus prompt | 0 | 1 | 1 | 1 |

**Table A.2. Second follow-up.**

| Client | Comparison minus reference | Difference | Exact *p* | Holm *p* |
|---|---|---:|---:|---:|
| Claude Code | Rule hook minus bare hook | +48.9 | 2.596 × 10⁻⁹ | 2.077 × 10⁻⁸ |
| Claude Code | Reason hook minus bare hook | +40.0 | 4.335 × 10⁻⁶ | 2.168 × 10⁻⁵ |
| Claude Code | Full hook minus rule hook | +2.2 | 1 | 1 |
| Claude Code | Rule hook minus prompt | −28.9 | 4.499 × 10⁻⁶ | 2.168 × 10⁻⁵ |
| Codex | Rule hook minus bare hook | +46.7 | 4.311 × 10⁻⁸ | 3.017 × 10⁻⁷ |
| Codex | Reason hook minus bare hook | +24.4 | 0.004160 | 0.01248 |
| Codex | Full hook minus rule hook | −4.4 | 0.7135 | 1 |
| Codex | Rule hook minus prompt | −42.2 | 4.410 × 10⁻⁷ | 2.646 × 10⁻⁶ |

For the first follow-up, the two tests of the rule hook against the bare hook are in Supplement S5. `docs/upstream-results.md` gives the other six.

**Block-preserving check (exploratory).** When only swaps within a block are allowed, five of the six significant results of the main study stayed below 0.05. The exception was the wave 2 Codex comparison between prompt and rule hook. Its adjusted *p* rose from 0.00409 to 0.05859. In the first follow-up the adjusted *p* for the rule hook rose to 0.50. In the second follow-up all six results stayed below 0.05.

## Appendix B. Sources and licenses of the extracted code

**Table B.1. Repositories behind the follow-up tasks.**

| Candidate | Repository | Revision | License |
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

<small>The three repositories of the first follow-up supplied other target files at the same revision.</small>

The DarkFi task (Table B.1) was excluded at screening. Its excerpt remains in the materials under the AGPL.

## Appendix C. Run record

**Table C.1. Runs with small models, December 2026.**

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

<small>Costs are those reported by Claude Code. Times and gaps come from local records. A gap is given where a hash file was written for that run.</small>

One screening trial failed during setup and has no start time. The 531 results of the original run (Table C.1) include one trial that the Docker outage stopped without an outcome. The Sanity trial interrupted by the pause left no result file and no cost record, and it ran again after the pause. The scored comparison therefore has 530 + 31 + 69 = 630 outcomes.

**Table C.2. Runs of the frontier round, 22 December 2026.**

| Block | Run | First start | Last start | Claude Code trials | Codex trials | Claude Code USD |
|---|---|---|---|---:|---:|---:|
| 1 | 20261222-183541 | 11:35:45 | 12:12:44 | 55 | 55 | 6.61 |
| 2 | 20261222-191323 | 12:13:27 | 12:43:05 | 40 | 45 | 4.97 |
| 3 | 20261222-194337 | 12:43:42 | 13:13:08 | 40 | 45 | 5.09 |
| All | | | | 135 | 145 | 16.67 |

<small>All three blocks come from one plan with seed 20261229. Start times are in UTC, from the column `started_at` of `frontier-trials.csv`. The name of a run is in local time, UTC+7.</small>
