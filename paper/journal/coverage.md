# Which test recomputes which table

This map covers every table of the [manuscript](../manuscript.md) and the [supplement](../supplement.md), and Figure 1. The tests
are in [tests](../../tests). `paper/check_format.py` fails if a table or figure has no entry here.

- **recomputed**: a test reads the printed cells and compares the numbers with the released data or with a calculation.
- **partly**: a test does this for some columns or rows only, or it checks the released numbers but not the printed cells.
- **not recomputed**: no test compares the printed numbers with anything. The last column says why.

Only the numbers in the tables count here. Many tests also check single sentences.

## Manuscript

| Item | Status | Tests | What the tests leave out |
|---|---|---|---|
| Table 1 | partly | `test_paper_tables.py::test_table_1_funnel`, `test_revision.py::test_pilot_2_counts` | The 36 candidate rules and the 7 rules dropped before task construction. These numbers come from the reports in `docs/`, not from released data. |
| Table 2 | partly | `test_paper_tables.py::test_table_2_samples` | The names of the tasks that waves 1 to 3 excluded. The released data has only the number of screening trials, so the test checks how many names there are. |
| Table 3 | not recomputed | - | A table of definitions with no numbers. |
| Table 4 | recomputed | `test_claims.py::test_frontier_gate` | The check and command columns are words. |
| Table 5 | recomputed | `test_claims.py::test_task_level_effects_of_the_small_models`, `test_paper_tables.py::test_table_5_first_follow_up_and_planned_tests` | - |
| Table 6 | recomputed | `test_paper_tables.py::test_table_6_main_study` | - |
| Table 7 | recomputed | `test_paper_tables.py::test_table_7_second_follow_up` | - |
| Table 8 | recomputed | `test_paper_tables.py::test_table_8_reach_and_first_denial`, `test_revision.py::test_denial_order` | - |
| Table 9 | recomputed | `test_claims.py::test_effect_among_blocked_trials` | - |
| Table 10 | recomputed | `test_claims.py::test_frontier_outcomes` | - |
| Table 11 | recomputed | `test_claims.py::test_frontier_contrasts` | The numbers are compared with the released `frontier-contrasts.csv`. |
| Table 12 | recomputed | `test_claims.py::test_frontier_process` | - |
| Table 13 | recomputed | `test_claims.py::test_same_task_comparison`, `test_claims.py::test_figure_adds_up_to_the_same_task_table` | - |
| Table A.1 | recomputed | `test_paper_tables.py::test_table_a1_planned_tests_of_the_main_study`, `test_paired_blocks.py::test_all_swaps_and_holm` | The first test compares the cells with `contrasts.csv`. The second recomputes that file from the trials. |
| Table A.2 | recomputed | `test_paper_tables.py::test_table_a2_planned_tests_of_the_second_follow_up` | The Holm values are compared with `fifteen-contrasts.csv`. The rest is recomputed from the trials. |
| Table B.1 | recomputed | `test_paper_tables.py::test_table_b1_repositories` | The cells are compared with the `upstream.json` files in `tasks/`. |
| Table C.1 | recomputed | `test_paper_tables.py::test_table_c1_runs_with_small_models` | The cells are compared with `run-record.csv`. |
| Table C.2 | recomputed | `test_claims.py::test_frontier_size_and_cost` | - |
| Figure 1 | recomputed | `test_claims.py::test_figure_matches_its_script`, `test_claims.py::test_figure_adds_up_to_the_same_task_table` | - |

## Supplement

| Item | Status | Tests | What the tests leave out |
|---|---|---|---|
| Table S1 | recomputed | `test_claims.py::test_reach_by_task` | The command column is words. |
| Table S2 | recomputed | `test_claims.py::test_supplement_synthesis` | - |
| Table S3 | recomputed | `test_claims.py::test_reach_by_task` | - |
| Table S4 | recomputed | `test_claims.py::test_supplement_scorings` | - |
| Table S5 | partly | `test_claims.py::test_supplement_audits_match_their_reports` | The test compares the table with `docs/claims-audit.md`. The counts themselves need the private logs. |
| Table S6 | recomputed | `test_claims.py::test_supplement_replication_plan` | The numbers come from a formula, not from data. |
| Table S7 | recomputed | `test_claims.py::test_supplement_counts_by_client` | - |
| Table S8 | recomputed | `test_claims.py::test_messages_of_the_appendix` | The texts are compared with `study.toml`, and the words are counted again. |
| Table S9 | recomputed | `test_claims.py::test_supplement_tokens_and_cost` | - |
| Table S10 | not recomputed | - | A list of files with no numbers. |
| Table S11 | recomputed | `test_claims.py::test_supplement_effort_by_part` | - |
