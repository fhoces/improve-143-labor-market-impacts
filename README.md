# Improvement of "Labor market impacts of AI: A new measure and early evidence" (Massenkoff and McCrory)

Maxim Massenkoff and Peter McCrory, "Labor market impacts of AI: A new measure and early evidence", Anthropic, 2026
(a note with a technical appendix).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 9 December 2026. It holds code and notes only, no data.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors posted two result files and no code | the authors (files not copied here) |
| `improved/` | Python code that builds the exposure measure, by task and by occupation, from public inputs | the census project |

## How to get the data

Every input is public. None is stored here.

1. **The authors' group's dataset** on Hugging Face, https://huggingface.co/datasets/Anthropic/EconomicIndex (download
   the whole dataset, or the files below). Point the environment variable `AEI_DIR` at your copy.
   - `labor_market_impacts/job_exposure.csv` and `task_penetration.csv`: the authors' results, used for the checks.
   - The four usage files: `release_2025_09_15/data/intermediate/aei_raw_claude_ai_2025-08-04_to_2025-08-11.csv`,
     `aei_raw_1p_api_2025-08-04_to_2025-08-11.csv`, and `release_2026_01_15/data/intermediate/aei_raw_claude_ai_2025-11-13_to_2025-11-20.csv`,
     `aei_raw_1p_api_2025-11-13_to_2025-11-20.csv`. These are aggregate counts by task; the conversations are private.
   - `robot_exposure/robot_exposure_tasks.csv`, column `time_share`: a later release of the same group, used as a
     stand-in for the time each task takes (the paper's own time fractions were not published).
2. **The task ratings of Eloundou, Manning, Mishkin and Rock** ("GPTs are GPTs"), from their public repository
   https://github.com/openai/GPTs-are-GPTs: `data/full_labelset.tsv` (task list, task to occupation map, ratings) and
   `data/national_May2021_dl.csv` (BLS occupation employment, May 2021). Put both in `inputs/` under your working
   folder, and point `WORK_DIR` at that folder.

No new data were obtained in the improvement.

## Running

Python 3 with pandas and scipy. With `AEI_DIR` and `WORK_DIR` set, and `out/` created under `WORK_DIR`:

    python3 -I improved/code/01_last_link.py $AEI_DIR/labor_market_impacts/task_penetration.csv out/tier1.csv
    python3 -I improved/code/02_counts.py
    python3 -I improved/code/02b_work_usage.py
    python3 -I improved/code/03_task_value.py
    python3 -I improved/code/04_task_compare.py
    python3 -I improved/code/01_last_link.py out/task_value.csv out/job_exposure_ours.csv a-i,a-ii,a-iii

Run from `WORK_DIR`. Each step takes seconds to minutes. `improved/README.md` says what each script writes.
