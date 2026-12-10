"""Tier 2, action 7: our task values against the authors' task_penetration.csv.

Our values are by full_labelset.tsv row; the posted file has one value per statement. For the
comparison a statement takes the largest value over its rows (rows differ only where beta
differs across occupations, and under the employment split).

Output: out/task_compare.csv (one row per statement: file value, our four values, the four
counts, WorkUsage), out/task_compare_stats.csv, and the 50 largest gaps of the default printed.
Run: python3 -I code/04_task_compare.py
"""
import os
import pandas as pd

HF = os.environ.get('AEI_DIR', 'data/hf-EconomicIndex').rstrip('/') + '/'   # a copy of huggingface.co/datasets/Anthropic/EconomicIndex
WORK = os.environ.get('WORK_DIR', '.').rstrip('/') + '/'   # the folder holding inputs/ and out/
V = ['value', 'value_a5', 'value_a6s', 'value_a6e']

tp = pd.read_csv(HF + 'labor_market_impacts/task_penetration.csv')
print(f'posted: rows {len(tp)}, zero rows {(tp.penetration == 0).sum()}, positive distinct '
      f'{tp[tp.penetration > 0].task.nunique()}, min positive {tp[tp.penetration > 0].penetration.min()}, '
      f'max {tp.penetration.max()}')
tp = tp.drop_duplicates('task').set_index('task').penetration.rename('file')

t = pd.read_csv(WORK + 'out/task_value.csv')
agg = {v: 'max' for v in V}
agg.update({x: 'first' for x in ['n_claude_aug', 'n_api_aug', 'n_claude_nov', 'n_api_nov',
                                 'WorkUsage', 'WorkUsage_alt', 'AutoShare', 'alpha']})
agg['beta'] = lambda x: '/'.join(str(b) for b in sorted(set(x)))
s = t.groupby('task').agg(agg).join(tp)
s['gap'] = (s.value - s.file).abs()
s.sort_values('gap', ascending=False).to_csv(WORK + 'out/task_compare.csv')

rows = []
for v in V:
    o, f = s[v], s.file
    both = (o > 0) & (f > 0)
    within = both & ((o - f).abs() <= 0.04 * f)
    rows.append(dict(variant=v, ours_positive=int((o > 0).sum()), file_positive=int((f > 0).sum()),
                     both_positive=int(both.sum()), ours_only=int(((o > 0) & (f == 0)).sum()),
                     file_only=int(((o == 0) & (f > 0)).sum()), within_4pct_of_both=int(within.sum()),
                     exact_4dp=int((both & (o == f)).sum()),
                     median_abs_gap_both=round((o - f)[both].abs().median(), 4),
                     ours_min_pos=o[o > 0].min(), ours_max=o.max()))
st = pd.DataFrame(rows)
st.to_csv(WORK + 'out/task_compare_stats.csv', index=False)
print(st.to_string(index=False))

# near the gate: do tasks with WorkUsage 85 to 115 explain the set differences?
for v, wcol in (('value', 'WorkUsage'), ('value_a5', 'WorkUsage_alt')):
    o, f = s[v], s.file
    diff = ((o > 0) != (f > 0))
    near = s[wcol].between(85, 115)
    print(f'{v}: set differences {diff.sum()}, of them with {wcol} 85 to 115: {(diff & near).sum()}; '
          f'ours-only near gate {(diff & near & (o > 0)).sum()}, file-only near gate {(diff & near & (f > 0)).sum()}')
o, f = s.value, s.file
fo = s[(o == 0) & (f > 0)]
print('file-only (default): WorkUsage 0', (fo.WorkUsage == 0).sum(), '| 0<WU<100', ((fo.WorkUsage > 0) & (fo.WorkUsage < 100)).sum(),
      '| WU>=100 (beta gate)', (fo.WorkUsage >= 100).sum())
oo = s[(o > 0) & (f == 0)]
print('ours-only (default): WorkUsage quartiles', oo.WorkUsage.quantile([.25, .5, .75]).round(0).tolist())
pd.set_option('display.width', 250)
top = s.sort_values('gap', ascending=False).head(50).reset_index()
top['task'] = top.task.str[:60]
print(top[['task', 'file', 'value', 'beta', 'n_claude_aug', 'n_api_aug', 'n_claude_nov', 'n_api_nov',
           'WorkUsage']].to_string(index=False))
