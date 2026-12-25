# Cover letter (draft)

[to fill: date]

To Dr. Dalia, Dr. Di Sorbo, Dr. Pagano, Dr. Panichella, Dr. Regano and Dr. Visaggio, Journal of Systems and Software

**Special Issue on Reliable and Trustworthy Automated Software Engineering**

Dear Dr. Dalia, Dr. Di Sorbo, Dr. Pagano, Dr. Panichella, Dr. Regano and Dr. Visaggio,

Please consider the manuscript "Does the denial message matter? Coding agents after a blocked command, from small to
frontier models" for the special issue.

Projects can use a hook to block a command of a coding agent. The agent may then skip a check that the project requires.
We tested whether the text of the denial changes this. The studies ran full tasks in Claude Code and Codex CLI. We scored
each trial from process records: the required check ran on the final source, and no violation was recorded.

There are two main findings.

- With two small models, a denial that stated the rule and named the approved command led to more compliant completions
  than a bare denial. The tasks were chosen because both agents often broke the rule.
- With two frontier models, 182 of 183 trials with a denial ended in compliant completion. Six planned tests found no
  difference between the messages. In exploratory measures, the bare denial cost more calls before the approved command.

The comparison between small and frontier models was not randomized, and the paper says so.

The work fits the special issue because it is an empirical study of how reliably agents complete required checks when a
tool call is blocked. It also shows that passing hidden checks does not prove that a required check ran. The protocol of
the frontier round was public before its first trial. The harness, tasks, analysis code and numeric trial tables are
shared. The raw client logs stay private, because they can contain account and system details.

The manuscript is not under review elsewhere. The author declares no competing interests.
The research received no specific grant. The manuscript describes the use of AI tools in the research and in the writing.

Sincerely,

Phuc Truong Le Vinh
Independent Researcher, Ho Chi Minh City, Vietnam
