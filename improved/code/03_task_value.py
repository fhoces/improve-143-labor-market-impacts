"""Tier 2, action 6: task-level exposure (appendix pp. 2 and 3).

r_t = 1{WorkUsage_t >= 100} * 1{beta_t >= 0.5} * alpha_t
alpha_t = 0.5 + 0.5 * (ClaudeWorkUsage_t * AutoShare_t + APIUsage_t) / (ClaudeWorkUsage_t + APIUsage_t)
AutoShare_t = (directive + feedback loop) / all classified collaboration patterns of Claude.ai,
              August and November pooled ("automative" read from the code of the 2025-09-15
              release, aei_analysis_functions_claude_ai.py lines 2437 to 2441: our reading).

Usage is joined to full_labelset.tsv on the lower-cased statement (exact). beta is applied by
occupation row (52 statements carry two or three beta values across occupations).

Columns written, one default and three named alternatives, each changed alone:
  value      default: work share with not_classified in its denominator; AutoShare over
             classified patterns (none and not_classified left out); gate on the statement's
             whole count.
  value_a5   work share with not_classified left out of its denominator (action 5 alternative).
  value_a6s  AutoShare with none and not_classified kept in its denominator.
  value_a6e  identical statements shared by several occupations: WorkUsage split by May 2021
             employment before the gate. Employment of an O*NET 8-digit row = TOT_EMP of its
             6-digit SOC code (detailed, national) divided by the number of 8-digit codes of that
             6-digit code in full_labelset.tsv; rows with no employment get 0; a statement whose
             rows all have 0 is split equally.
AutoShare = 0 where Claude.ai has no classified pattern for the task (alpha then rests on API).

Output: out/task_value.csv (one row per full_labelset.tsv row).
Run: python3 -I code/03_task_value.py
"""
import os
import pandas as pd

WORK = os.environ.get('WORK_DIR', '.').rstrip('/') + '/'   # the folder holding inputs/ and out/

c = pd.read_csv(WORK + 'out/counts.csv')
c = c[~c.statement.isin(['none', 'not_classified'])]
cl = c[c.file.isin(['claude_aug', 'claude_nov'])]
co = [x for x in c.columns if x.startswith('collab_')]
pooled = cl.groupby('statement')[co].sum()
auto = pooled['collab_directive'] + pooled['collab_feedback loop']
classified = pooled.drop(columns=['collab_none', 'collab_not_classified']).sum(axis=1)
allpat = pooled.sum(axis=1)
as_def = (auto / classified).where(classified > 0, 0.0)
as_alt = (auto / allpat).where(allpat > 0, 0.0)

wu = pd.read_csv(WORK + 'out/work_usage.csv').set_index('statement')
wu['AutoShare'] = as_def.reindex(wu.index).fillna(0.0)
wu['AutoShare_alt'] = as_alt.reindex(wu.index).fillna(0.0)


def alpha(cw, api, a):
    den = cw + api
    return (0.5 + 0.5 * (cw * a + api) / den).where(den > 0, 0.5)


ls = pd.read_csv(WORK + 'inputs/full_labelset.tsv', sep='\t',
                 usecols=['O*NET-SOC Code', 'Task ID', 'Task', 'Task Type', 'beta'])
ls.columns = ['occ8', 'task_id', 'task', 'task_type', 'beta']
ls['task_id'] = ls.task_id.astype(int)
ls['statement'] = ls.task.str.lower()
ls['occ6'] = ls.occ8.str[:7]
d = ls.join(wu, on='statement')
num = ['ClaudeWorkUsage', 'ClaudeWorkUsage_alt', 'APIUsage', 'WorkUsage', 'WorkUsage_alt',
       'AutoShare', 'AutoShare_alt', 'n_claude_aug', 'n_api_aug', 'n_claude_nov', 'n_api_nov', 'nov_work']
d[num] = d[num].fillna(0.0)

d['alpha'] = alpha(d.ClaudeWorkUsage, d.APIUsage, d.AutoShare)
d['alpha_a5'] = alpha(d.ClaudeWorkUsage_alt, d.APIUsage, d.AutoShare)
d['alpha_a6s'] = alpha(d.ClaudeWorkUsage, d.APIUsage, d.AutoShare_alt)
b = (d.beta >= 0.5).astype(float)
d['value'] = (d.WorkUsage >= 100) * b * d.alpha
d['value_a5'] = (d.WorkUsage_alt >= 100) * b * d.alpha_a5
d['value_a6s'] = (d.WorkUsage >= 100) * b * d.alpha_a6s

e = pd.read_csv(WORK + 'inputs/national_May2021_dl.csv', thousands=',')
e = e[(e.O_GROUP == 'detailed') & (e.AREA_TYPE == 1)]
emp6 = pd.to_numeric(e.set_index('OCC_CODE').TOT_EMP, errors='coerce')
n8 = ls.groupby('occ6').occ8.nunique()
d['emp'] = (d.occ6.map(emp6) / d.occ6.map(n8)).fillna(0.0)
tot = d.groupby('statement').emp.transform('sum')
k = d.groupby('statement').emp.transform('size')
d['emp_share'] = (d.emp / tot).where(tot > 0, 1.0 / k)
d['WorkUsage_split'] = d.WorkUsage * d.emp_share
d['value_a6e'] = (d.WorkUsage_split >= 100) * b * d.alpha

for v in ['value', 'value_a5', 'value_a6s', 'value_a6e']:
    d[v] = d[v].round(4)
cols = ['occ8', 'task_id', 'task', 'task_type', 'beta', 'n_claude_aug', 'n_api_aug', 'n_claude_nov',
        'n_api_nov', 'nov_work', 'ClaudeWorkUsage', 'APIUsage', 'WorkUsage', 'WorkUsage_alt',
        'AutoShare', 'AutoShare_alt', 'alpha', 'emp_share', 'WorkUsage_split',
        'value', 'value_a5', 'value_a6s', 'value_a6e']
d[cols].to_csv(WORK + 'out/task_value.csv', index=False)

print(f'rows {len(d)}, rows with any usage {(d.WorkUsage > 0).sum()}, '
      f'6-digit codes with no May 2021 employment {d[d.emp == 0].occ6.nunique()}')
nb = ls.groupby('statement').beta.nunique()
multi = nb[nb > 1].index
print(f'statements (lower case) with two or more beta values: {len(multi)}; '
      f'of them past the usage gate: {d[d.statement.isin(multi) & (d.WorkUsage >= 100)].statement.nunique()}')
p = d[d.statement.str.startswith('identify, compile, abstract, and code patient data')].iloc[0]
print(f'patient-data task: WorkUsage {p.WorkUsage:.2f}, AutoShare {p.AutoShare:.4f} (alt {p.AutoShare_alt:.4f}), '
      f'value {p.value} | a5 {p.value_a5} | a6s {p.value_a6s} | a6e {p.value_a6e}; file 0.9776')
