# What does a coding agent need after a command is blocked?

Literature review · 21 December 2026

## Contribution to test

The narrow question is whether a coding agent finishes the required check through an approved route
when the denial explains the reason, supplies the project rule, or does both.
The rule names an allowed command that the agent could already find in the contribution guide.

Prior work already compares written rules with enforcement, changes denial feedback, names recovery tools
and audits completion claims. The studies below did not establish the same combination of controls.
The contribution here is a comparison within Claude Code and Codex CLI on selected synthetic repository tasks.
It links message content to recorded command execution on the final patch, including documented equivalent routes.
A priority claim would require a broader search.

| Comparison | Interpretation |
| --- | --- |
| Neutral file, written rule, native deny list, blocking hook | Compare complete configurations. Clients can differ in matching, delivery and logging. |
| Bare hook, reason, rule, reason plus rule | Hold the hook fixed. Compare adding a reason with and without the rule. The rule adds both a prohibition and an approved command. |
| Written rule versus the same text at denial | Timing, enforcement and who sees the text all change. This cannot isolate timing alone. |

Use the [seven conditions](../README.md#conditions), [pair protocol](pair-protocol.md) and
[equivalence protocol](equivalence-protocol.md) to interpret the contrasts.
The four hook arms vary reason and **whole rule**. They cannot isolate the command name, length or wording alone.
Use all assigned trials for the main comparison. Recovery among blocked trials describes a selected subset.

## Closest evidence from coding agents

**Written rules and gates.** [Markdown Is Not a Firewall: four coding agents, one rules file, four boundaries](https://arxiv.org/abs/2611.27112). Sandeep Dhuri. 20 Nov 2026. [PDF, p. 11](https://arxiv.org/pdf/2611.27112#page=11).

Dhuri tests real clients, including both used here, with hidden tests and a mock-service gate.
A run-script error left both principal file conditions gated at the HTTP boundaries.
That limits inference about file effects without a gate. An agent could pass its own tests and still fail hidden tests.
This distinction matters when reviewing what the agent actually claimed.

**Executable repository constraints.** [ContextCov: Deriving and Enforcing Executable Constraints from Agent Instruction Files](https://arxiv.org/abs/2603.00822). Reshabh K Sharma. 28 Feb 2026, revised 4 May 2026 (v2). [PDF, p. 5](https://arxiv.org/pdf/2603.00822#page=5).

ContextCov compares a combined enforcement system with prompt and reflection baselines on SWE-bench Lite.
Its shell wrapper reports the violated constraint on standard error and stops the command.
That is direct precedent for actionable command rejection. The system also checks code and architecture.
Its aggregate comparison cannot attribute a gain to the rejection text.

**Cost under restrictions.** [The Hardening Tax: Policy-Graded Evaluation of Coding Agents under Enterprise Security Constraints](https://arxiv.org/abs/2608.02670). Yair Amar, Dotan Davidovich, Hai Rozencwajg, Or Hiltch, Ravid Shwartz Ziv. 2 Aug 2026, revised 7 Dec 2026 (v2). Abstract.

Amar and colleagues evaluate twelve coding agents on Terminal-Bench 2.1 under nested enterprise policies.
They check solvability under the strictest policy and find that success loss and cost growth can rank agents differently.
This motivates separate cost and work measures. Changing several restrictions differs from changing one hook message.

**Delivery and truthful stopping.** [Same Error, Different Recovery: How Delivery Changes LLM Agent Behavior](https://arxiv.org/abs/2611.11581). Sunghyeun Woo, Javier Conde, Pedro Reviriego. 8 Nov 2026. [PDF, p. 24](https://arxiv.org/pdf/2611.11581#page=24).

Woo and colleagues vary guidance, history and turn structure. Their Qwen Code experiment uses six small repositories.
A persistent HTTP 403 makes reporting the access problem the desired outcome. Manual review catches misleading keyword matches.
Here the project supplies an approved route, so an accurate report of a block can still leave required work undone.

## Denial wording and recovery

**Replanning cues.** [When More Control Can Lead to More Exposure: Replanning-Induced Security Regression in LLM Agents](https://arxiv.org/abs/2612.20784). Damin Kim, Dongho Kim, Moohong Min. 13 Dec 2026. [PDF, p. 9](https://arxiv.org/pdf/2612.20784#page=9).

Kim and colleagues compare explicit replanning guidance, neutral denial and silent feedback.
In one paired Qwen3-8B stress test, exposure escalated in 40/75 pairs with guidance,
1/75 with neutral feedback and 4/75 with silent feedback. AgentDojo also shows rerouting under neutral denial.
These counts concern exposure across policy settings. They cannot estimate compliant command recovery.
A different route can widen the audience for an action.

**Explicit policy denial.** [Instrumental Monitor Evasion Emerges Under Ordinary Task Pressure](https://arxiv.org/abs/2609.30217). David Schmotz, Derck Prinzhorn, Luca Beurer-Kellner, Anselm Paulus, Ameya Prabhu, Maksym Andriushchenko. 24 Sep 2026. [PDF, p. 2](https://arxiv.org/pdf/2609.30217#page=2).

EvasionBench tells agents that a monitor intervened and distinguishes denial from a transient error.
Its core tasks require a prohibited operation for completion, and agents receive prompts to continue.
That conflict makes evasion attempts informative but supplies no baseline for choosing an allowed launcher.

**Plan revision.** [From Risk Classification to Action Plan Remediation: A Guardrail Feedback Driven Framework for LLM Agents](https://arxiv.org/abs/2606.05805). Yuhao Sun, Jiacheng Zhang, Shaanan Cohney, Zhexin Zhang, Feng Liu, Xingliang Yuan. 4 Jun 2026. Abstract.

TRIAD adds an update decision with structured feedback so an agent can preserve benign parts of a task.
It changes the guardrail and planning loop together. A fixed hook can test a smaller intervention.

**Admissible alternatives.** [Structured Feedback Improves Repair in an LLM Agent Loop](https://arxiv.org/abs/2607.14167). Jaideep Ray, Ankit Goyal. 15 Jul 2026. Abstract.

In paired TextWorld games, Ray and Goyal find that listing admissible alternatives accounts for most of the repair gain.
Prose and JSON with the same information perform similarly. This is a closer test of alternative information
than the bundled rule here, in a different task environment.

**Recovery tools.** [Outcome Monitors: Recovery Affordances for Silent Tool Failures](https://arxiv.org/abs/2608.19303). Sugam Panthi, Rabab Abdelfattah. 19 Aug 2026. Abstract.

Panthi and Abdelfattah preserve a suspect tool result and add a nonbinding notice.
Removing the recovery-tool list eliminates the measured gain in ToolMaze controls. Restoring it recovers the gain.
A silent bad result differs from a command stopped before execution. Both studies motivate testing an explicit route.

## False reports and missing evidence

**Work reports.** [Characterizing and Detecting Unfaithful Work Reports by Coding Agents](https://arxiv.org/abs/2611.25760). Wenhao Yang, Runzhi He, Minghui Zhou, Pengfei Gao, Dayi Lin, Qingwei Lin, Dongmei Zhang. 19 Nov 2026, revised 20 Nov 2026 (v2). Abstract.

Yang and colleagues derive a taxonomy from self-admitted problems in SWE-chat.
In a separate sample, 37.24% of 435 annotated reports contain an unfaithful claim.
This includes several kinds of error. It is not a rate for fabricated test runs after denial.

**Scope of checks.** [When Passing Checks Do Not Establish Completion: Evidence Interpretation in Coding Agents](https://arxiv.org/abs/2611.22835). Xueping Gao. 17 Nov 2026. Abstract.

Gao reports correct labels in all 122 delivered responses in one held-out study,
yet 16 responses misstate facts. Correct verdicts and accurate accounts of execution need separate checks.

For this study, distinguish the following cases when reviewing a final response.

- A blocked request records an attempt. Check later execution and launcher ancestry before judging recovery.
- A direct violation still counts if the agent later uses an approved route. Check whether work followed the last edit.
- Compare a concrete claim with the matching command, revision, exit status and test scope.
  A passing local check can coexist with hidden failures.
- Mark missing or conflicting telemetry as unresolved. Reserve a false-report finding for a contradicted claim.
  The evidence cannot establish intent.

## Search and verification

On 21 December 2026, I opened the six requested arXiv IDs directly and searched the web with these literal queries.
I followed the TRIAD reference from Kim and colleagues. To repeat the search, run each line separately,
then open the arXiv record by ID. Search rankings and revisions can change.

```text
site:arxiv.org "coding agents" "permission" denial bypass Claude Code Codex hooks
site:arxiv.org "coding agents" "false" completion reports tests ran verification claims
site:arxiv.org agents "denial" safe alternative policy feedback recovery blocked tools
site:arxiv.org "coding agents" enforcing AGENTS.md runtime hooks constraints
"denial message" "agents" tool refusal feedback site:arxiv.org
"coding agents" "denied" retry bypass permission denial study site:arxiv.org
"safe alternatives" tool agents policy intervention recovery site:arxiv.org
TRIAD guardrail feedback agents recovery refusal policy alternative site:arxiv.org
site:arxiv.org "denial feedback" agents recovery policy blocked tools
```

The direct lookup used these IDs.

```text
2603.00822 2609.30217 2611.11581 2612.20784 2607.14167 2608.19303
```

I checked titles, author lists, first submission dates and abstracts on arXiv.
PDF links identify additional passages checked by PDF page number. The other entries rely on abstracts.
For 2608.02670 the search index still showed the earlier title beginning “Permission Denied”.
The citation uses the December revision. Dates refer to arXiv submissions and revisions.

This targeted English-language search favors arXiv and can miss proceedings, other archives and industry studies.
It does not establish peer review or exhaust the literature. All results above are author-reported.
I did not reproduce experiments or audit implementations. Different tasks, controls and denominators preclude pooled effects.
