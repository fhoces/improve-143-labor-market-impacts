"""Last link of Massenkoff and McCrory (2026): job-level exposure from task values.

R_o = sum_t(w_t * r_t) / sum_t(w_t) over the tasks of occupation o (appendix p. 4).

Usage:
  python3 -I 01_last_link.py TASKFILE OUTFILE [VARIANTS]
TASKFILE has columns task, penetration (one value per statement), or, for tier 3, the
row-level out/task_value.csv (columns occ8, task_id, value: one value per full_labelset.tsv row,
since beta is applied by occupation row), joined on (occ8, task_id).
VARIANTS is a comma list such as a-ii; default all nine.

Weights: a = time_share of the later release (robot_exposure_tasks.csv, stand-in input),
         b = equal weights, c = Core tasks weight 2, all others (Supplemental, missing) weight 1.
8 to 6 digits: i = plain mean of the 8-digit occupations' R,
               ii = all tasks of the 6-digit code pooled, weights renormalised,
               iii = the .00 occupation alone.
Under weight a, tasks with no time share are dropped and the weights renormalised.
"""
import os
import sys
import pandas as pd
from scipy.stats import spearmanr

HF = os.environ.get('AEI_DIR', 'data/hf-EconomicIndex').rstrip('/') + '/'   # a copy of huggingface.co/datasets/Anthropic/EconomicIndex
WORK = os.environ.get('WORK_DIR', '.').rstrip('/') + '/'   # the folder holding inputs/ and out/

taskfile, outfile = sys.argv[1], sys.argv[2]
want = sys.argv[3].split(',') if len(sys.argv) > 3 else None

tp = pd.read_csv(taskfile)
rowlevel = {'occ8', 'task_id', 'value'} <= set(tp.columns)
if rowlevel:
    tp = tp[['occ8', 'task_id', 'value']].rename(columns={'value': 'penetration'})
else:
    tp = tp[['task', 'penetration']]
    # identical statements carry identical values in the posted file; keep one
    assert tp.groupby('task').penetration.nunique().max() == 1
    tp = tp.drop_duplicates('task')

ls = pd.read_csv(WORK + 'inputs/full_labelset.tsv', sep='\t',
                 usecols=['O*NET-SOC Code', 'Task ID', 'Task', 'Task Type'])
ls.columns = ['occ8', 'task_id', 'task', 'task_type']
ls['task_id'] = ls.task_id.astype(int)
rt = pd.read_csv(HF + 'robot_exposure/robot_exposure_tasks.csv',
                 usecols=['onetsoc_code', 'task_id', 'time_share'])
rt.columns = ['occ8', 'task_id', 'time_share']

if rowlevel:
    d = ls.merge(tp, on=['occ8', 'task_id'], how='left', validate='1:1')
else:
    d = ls.merge(tp, on='task', how='left', validate='m:1')
assert d.penetration.notna().all(), 'statement with no task value'
d = d.merge(rt, on=['occ8', 'task_id'], how='left', validate='1:1')
d['occ6'] = d.occ8.str[:7]
print(f'labelset rows {len(d)}, with time_share {d.time_share.notna().sum()}')

d['w_a'] = d.time_share
d['w_b'] = 1.0
d['w_c'] = (d.task_type == 'Core').map({True: 2.0, False: 1.0})

je = pd.read_csv(HF + 'labor_market_impacts/job_exposure.csv')
out = je.copy()
stats = []
for w in 'abc':
    x = d[d['w_' + w].notna()].copy()
    x['wr'] = x['w_' + w] * x.penetration
    g8 = x.groupby(['occ6', 'occ8'])[['wr', 'w_' + w]].sum()
    r8 = (g8.wr / g8['w_' + w]).rename('R').reset_index()
    vi = r8.groupby('occ6').R.mean()
    g6 = x.groupby('occ6')[['wr', 'w_' + w]].sum()
    vii = g6.wr / g6['w_' + w]
    viii = r8[r8.occ8.str.endswith('.00')].set_index('occ6').R
    for k, v in (('i', vi), ('ii', vii), ('iii', viii)):
        name = f'{w}-{k}'
        if want and name not in want:
            continue
        col = out.occ_code.map(v.round(4))
        out[name] = col
        f, o = out.observed_exposure, col
        has = o.notna()
        within = (has & ((o - f).abs() <= 0.04 * f + 1e-12)).sum()
        zeros = ((f == 0) & (o == 0)).sum()
        rho = spearmanr(f[has], o[has]).statistic
        cp = col[out.occ_code == '15-1251'].iloc[0]
        stats.append(dict(variant=name, n_with_value=int(has.sum()), within_4pct=int(within),
                          zeros_agree=int(zeros), file_zeros=int((f == 0).sum()),
                          ours_zero_file_pos=int(((f > 0) & (o == 0)).sum()),
                          spearman=round(rho, 4), cp_15_1251=cp,
                          cp_within_4pct=bool(abs(cp - 0.7451) <= 0.04 * 0.7451)))

out.to_csv(outfile, index=False)
st = pd.DataFrame(stats)
st.to_csv(outfile.replace('.csv', '_stats.csv'), index=False)
print(st.to_string(index=False))
