# Improvement of "Labor market impacts of AI: A new measure and early evidence" (Massenkoff and McCrory, 2026)

Built on 2026-12-09 by the census of quantitative analyses of AI and the US economy. Our code rebuilds
the authors' exposure measure, by task and by occupation, from the formulas of the appendix
(pp. 2 to 4). The authors posted two result files and no code. Every input is public; see the top README for where to get each one.

## Inputs

- `inputs/full_labelset.tsv` and `inputs/national_May2021_dl.csv`: from the public repository of
  Eloundou et al. (github.com/openai/GPTs-are-GPTs, folder data/)
  (task ratings beta, task list, task to occupation map, May 2021 employment).
- From the authors' group's Hugging Face dataset (Anthropic/EconomicIndex), at `$AEI_DIR`:
  - `labor_market_impacts/job_exposure.csv` and `task_penetration.csv` (the authors' results);
  - the four usage files: `release_2025_09_15/data/intermediate/aei_raw_{claude_ai,1p_api}_2025-08-04_to_2025-08-11.csv`
    and `release_2026_01_15/data/intermediate/aei_raw_{claude_ai,1p_api}_2025-11-13_to_2025-11-20.csv`;
  - `robot_exposure/robot_exposure_tasks.csv`, column `time_share`: STAND-IN INPUT for the time
    fractions of Tamkin and McCrory (2025), which are not published;
  - `release_2025_09_15/data/intermediate/onet_task_statements.csv` (only to document the clusters
    the exact join drops).

## Order of the scripts

Run from `$WORK_DIR` with `python3 -I` (pandas, scipy); the scripts are in `code/` of this folder.

1. `code/01_last_link.py <taskfile> out/tier1.csv`: tier 1, the last link (R = sum w r / sum w)
   on the authors' `task_penetration.csv`, nine variants (weights a time share, b equal, c core
   double; 8 to 6 digits i mean, ii pooled, iii .00 only). Writes `out/tier1.csv`, `out/tier1_stats.csv`.
2. `code/02_counts.py`: task counts of the four usage files (GLOBAL). Writes `out/counts.csv`,
   `out/use_case_overall.csv`, `out/join_unmatched.csv`.
3. `code/02b_work_usage.py`: work-related usage. Writes `out/work_usage.csv`.
4. `code/03_task_value.py`: task value r = 1{WorkUsage >= 100} 1{beta >= 0.5} alpha, default and
   three named alternatives. Writes `out/task_value.csv` (one row per full_labelset row).
5. `code/04_task_compare.py`: our task values against `task_penetration.csv`. Writes
   `out/task_compare.csv`, `out/task_compare_stats.csv`; `out/task_compare_summary.txt` is its
   ten-line summary.
6. `code/01_last_link.py out/task_value.csv out/job_exposure_ours.csv a-i,a-ii,a-iii`: tier 3,
   the last link on our task values (column `value`, the default kept). Writes
   `out/job_exposure_ours.csv`, `out/job_exposure_ours_stats.csv`. `out/figure3_ours.csv` holds the
   ten occupations of Figure 3 (written by a one-off command, same numbers as that file).

## Choices

Default kept for every task: the work share of August keeps not_classified in its denominator;
AutoShare = (directive + feedback loop) over classified patterns (none and not_classified left
out), both months pooled; identical statements gated on their whole count. Tier 3 uses weights a
(time share, stand-in) with the plain mean of 8-digit occupations (a-i). Not built: the grouping of
"highly similar" tasks, the authors' August work-share imputation, the authors' time fractions.
