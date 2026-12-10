"""Tier 2, action 5: work-related usage by task.

WorkUsage = ClaudeWorkUsage (August + November) + APIUsage (August + November)  (appendix p. 2).

ClaudeWorkUsage, our substitute for the authors' unpublished imputation of August:
  November: the count of "work" in onet_task::use_case (a category missing from the file is 0;
            the crossed facet sums exactly to the task count in every row, so nothing is hidden).
  August:   the August count times the same task's November work share; where the task has no
            November use_case rows, the overall November work share (facet use_case).
  Work share, default: work / all use_case categories (not_classified included).
  Work share, named alternative (suffix _alt): "not_classified" left out of the denominator.
APIUsage: all 1P API traffic of the task, both months, not split by use case.

Input: out/counts.csv, out/use_case_overall.csv. Output: out/work_usage.csv.
Run: python3 -I code/02b_work_usage.py
"""
import os
import pandas as pd

WORK = os.environ.get('WORK_DIR', '.').rstrip('/') + '/'   # the folder holding inputs/ and out/
c = pd.read_csv(WORK + 'out/counts.csv')
c = c[~c.statement.isin(['none', 'not_classified'])]
uc = ['uc_coursework', 'uc_not_classified', 'uc_personal', 'uc_work']

w = c.pivot_table(index='statement', columns='file', values='count', aggfunc='sum').fillna(0)
nov = c[c.file == 'claude_nov'].set_index('statement')
has_uc = nov[uc].notna().any(axis=1)
tot = nov[uc].sum(axis=1)
work = nov.uc_work.fillna(0)
ncl = nov.uc_not_classified.fillna(0)

ov = pd.read_csv(WORK + 'out/use_case_overall.csv')
ov = ov[ov.file == 'claude_nov'].set_index('cluster_name').value
ov_def = ov['work'] / ov.sum()
ov_alt = ov['work'] / (ov.sum() - ov['not_classified'])
print(f'overall November work share: default {ov_def:.4f}, alternative {ov_alt:.4f}')

share_def = (work / tot).where(has_uc & (tot > 0))
den_alt = tot - ncl
share_alt = (work / den_alt).where(has_uc & (den_alt > 0))

out = w.rename(columns=lambda x: 'n_' + x).copy()
out['nov_work'] = work.reindex(out.index).fillna(0)
for sfx, sh, ovs in (('', share_def, ov_def), ('_alt', share_alt, ov_alt)):
    s = sh.reindex(out.index)
    out['share_source' + sfx] = s.notna().map({True: 'task', False: 'overall'})
    s = s.fillna(ovs)
    out['work_share' + sfx] = s
    out['ClaudeWorkUsage' + sfx] = out.n_claude_aug * s + out.nov_work
    out['APIUsage'] = out.n_api_aug + out.n_api_nov
    out['WorkUsage' + sfx] = out['ClaudeWorkUsage' + sfx] + out.APIUsage
out = out.reset_index()
out.to_csv(WORK + 'out/work_usage.csv', index=False)

print(f'statements {len(out)}; August share from the task {(out.share_source == "task").sum()}, '
      f'from the overall share {(out.share_source == "overall").sum()} '
      f'(of which with an August Claude.ai count {((out.share_source == "overall") & (out.n_claude_aug > 0)).sum()})')
p = out[out.statement.str.startswith('identify, compile, abstract, and code patient data')].iloc[0]
four = (p.n_claude_aug, p.n_api_aug, p.n_claude_nov, p.n_api_nov)
print('patient-data task: Claude Aug, API Aug, Claude Nov, API Nov =', four,
      'OK' if four == (57, 719, 60, 294) else 'CHECK FAILS')
print(f'  November work {p.nov_work:.0f}; WorkUsage default {p.WorkUsage:.2f}, alternative {p.WorkUsage_alt:.2f}')
