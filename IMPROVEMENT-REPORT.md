# Improvement report: Labor market impacts of AI

| | |
|---|---|
| Study | Labor market impacts of AI: A new measure and early evidence |
| Authors | Maxim Massenkoff and Peter McCrory (Anthropic), 2026 |
| Version used | The note with its technical appendix (PDF), and the two result files posted with it |
| Census score before | 4 of 7: materials cannot be re-run; the authors posted the result files, no code |
| Census score after | 5 of 7: re-run does not match; marks "our code" and "stand-in input" |
| Date | 9 December 2026 |
| Done by | Claude Opus 5.5, as the agent that wrote and ran the code and as a second agent that advised it, under the census project's improvement protocol |
| Cost | 4.01 dollars at list prices (writing and running the code 2.49; search for materials, advice and checks 1.52) |

## 1. Summary
The authors posted their exposure measure by task and by occupation, but not the code that builds it. This repository
adds Python code, written from the appendix's formulas, that builds both from public inputs: the usage counts by task
that the authors' group publishes, and the task ratings of Eloundou and co-authors. At the task level our values match
the authors' file closely. At the occupation level they do not: Computer Programmers, the paper's headline, comes out at
0.662 against the authors' 0.745. The likely cause is the one input we had to replace, the time each task takes.

## 2. What the authors published
Two result files on Hugging Face (`labor_market_impacts/job_exposure.csv`, 756 occupations, and `task_penetration.csv`,
17,998 task rows), named in the note's data statement. No code. On 9 December 2026 the folder still held only these
two files. Details in `original/README.md`.

## 3. What was improved
- **The task values** (`improved/code/02_counts.py`, `02b_work_usage.py`, `03_task_value.py`). From the four public
  usage files (August and November 2025, chat and API traffic), the code counts work-related use of each task, applies
  the paper's usage gate (100) and rating gate (0.5), and computes the paper's automation factor from the shares of
  automated and augmented use.
- **The occupation values** (`improved/code/01_last_link.py`). The paper's last step: a weighted mean of task values
  over each occupation's tasks, then from detailed to six-digit occupation codes, with nine named variants of weights
  and grouping.
- **The comparisons** (`improved/code/04_task_compare.py`, and the statistics written by `01_last_link.py`): ours
  against the authors' two files, row by row.

## 4. How it was checked
- Input sums: the four usage files sum to 964,494, 944,638, 999,875 and 971,525 observations, with 2,618, 2,056, 3,170
  and 2,253 distinct tasks, as counted before the build. One worked task (coding patient data) has the four counts
  57, 719, 60 and 294 that a hand check gave.
- Task level, against the authors' file: of the 1,348 statements the authors score above zero, 1,191 are above zero
  for us too, and 1,163 of those are within 4 percent (320 equal to four decimals). One statement is above zero only
  for us. The worked task gives 0.985 against the authors' 0.978.
- Occupation level, against the authors' file (the census match rule: Computer Programmers within 4 percent of 0.7451):
  0.6623, outside. 436 of the 756 occupations are within 4 percent, mostly occupations at zero in both (380 of the
  authors' 411 zeros agree). The rank correlation with the authors' values is 0.90. Two of the ten occupations of the
  paper's Figure 3 are within 4 percent.
- The same last step run on the authors' own task file gives Computer Programmers 0.6635, also outside. So the miss
  arises in the last step, not in our task values.
- The code in this repository was run end to end from a fresh folder, and every output file was identical to the
  run of record.

## 5. What it does not do
- It does not reproduce the headline. The occupation values miss the authors' file.
- It does not use the conversations. They are private; the code starts from the group's published counts.
- It does not build the authors' grouping of "highly similar" tasks, which the appendix names but does not define.

## 6. Choices the paper does not state
- **The time each task takes** (the weights of the last step): the paper uses time fractions from an earlier study of
  the same group that were never published. We use the `time_share` column of the group's later release as a stand-in.
  The one time fraction the paper prints (13 percent for a worked task) differs from the stand-in (19.5 percent). This
  is the likely cause of the miss: occupations with a single detailed code miss as often as those with several.
- **From detailed to six-digit occupations** (923 to 756): not stated. Three variants were run; the plain mean is kept
  (pooling gives the same numbers).
- **The task join**: usage clusters are joined to the task list on the exact statement, lower-cased. About 18 percent
  of the usage drops because the usage files use a later O*NET version. The authors seem to have done the same: of 241
  statements that a looser join would add, 238 are zero in their file.
- **The August work share**, which the authors imputed with a model they did not publish: we use each task's November
  share, and the overall November share where a task has none.
- **The automated patterns**: directive and feedback loop, as in the group's code for another release.
Every alternative and its effect is in `improved/README.md`.

## 7. How to get the data
All inputs are public. None is stored here. See the top README: the group's dataset on Hugging Face, and the Eloundou
and co-authors repository on GitHub. No new data were obtained.

## 8. How to run it
Python 3 with pandas and scipy. Set `AEI_DIR` and `WORK_DIR` and run the six commands in the top README. Minutes.

## 9. Files
- `original/`: a README on what the authors posted (two result files, no code).
- `improved/`: the code (five scripts) and its README (inputs, order, choices).
