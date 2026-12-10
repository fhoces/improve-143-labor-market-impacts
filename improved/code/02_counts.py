"""Tier 2, action 4: task counts from the four public usage files of the Anthropic Economic Index.

Keeps geo_id GLOBAL. Reads facet onet_task (onet_task_count), onet_task::collaboration
(onet_task_collaboration_count) and, in the November files, onet_task::use_case
(onet_task_use_case_count). cluster_name is the task statement in lower case, with
"::<category>" after it in the crossed facets. Also keeps the overall use_case counts
(facet use_case) for the November Claude.ai file.

Output: out/counts.csv, one row per statement and file, and out/use_case_overall.csv.
Run: python3 -I code/02_counts.py
"""
import os
import pandas as pd

HF = os.environ.get('AEI_DIR', 'data/hf-EconomicIndex').rstrip('/') + '/'   # a copy of huggingface.co/datasets/Anthropic/EconomicIndex
WORK = os.environ.get('WORK_DIR', '.').rstrip('/') + '/'   # the folder holding inputs/ and out/
FILES = {
    'claude_aug': 'release_2025_09_15/data/intermediate/aei_raw_claude_ai_2025-08-04_to_2025-08-11.csv',
    'api_aug': 'release_2025_09_15/data/intermediate/aei_raw_1p_api_2025-08-04_to_2025-08-11.csv',
    'claude_nov': 'release_2026_01_15/data/intermediate/aei_raw_claude_ai_2025-11-13_to_2025-11-20.csv',
    'api_nov': 'release_2026_01_15/data/intermediate/aei_raw_1p_api_2025-11-13_to_2025-11-20.csv',
}
EXPECT = {'claude_aug': (964494, 2618), 'api_aug': (944638, 2056),
          'claude_nov': (999875, 3170), 'api_nov': (971525, 2253)}
VARS = ['onet_task_count', 'onet_task_collaboration_count', 'onet_task_use_case_count']

rows, overall = [], []
for name, path in FILES.items():
    d = pd.read_csv(HF + path, usecols=['geo_id', 'facet', 'variable', 'cluster_name', 'value'],
                    keep_default_na=False, na_values=[''])
    g = d[d.geo_id == 'GLOBAL']
    t = g[g.variable == 'onet_task_count']
    s, n = t.value.sum(), t.cluster_name.nunique()
    ok = (round(s), n) == EXPECT[name]
    print(f'{name}: onet_task sum {s:,.0f}, distinct {n}, min {t.value.min():.0f}, expected {EXPECT[name]} -> {"OK" if ok else "SUM STOP"}')
    assert ok, 'sum stop'
    base = t[['cluster_name', 'value']].rename(columns={'cluster_name': 'statement', 'value': 'count'})
    base = base.set_index('statement')
    for var, pre in (('onet_task_collaboration_count', 'collab_'), ('onet_task_use_case_count', 'uc_')):
        x = g[g.variable == var]
        if x.empty:
            continue
        sp = x.cluster_name.str.rsplit('::', n=1, expand=True)
        x = pd.DataFrame({'statement': sp[0], 'cat': pre + sp[1], 'value': x.value.values})
        w = x.pivot_table(index='statement', columns='cat', values='value', aggfunc='sum')
        base = base.join(w, how='outer')
    base = base.reset_index()
    base.insert(0, 'file', name)
    rows.append(base)
    uc = g[g.variable == 'use_case_count'][['cluster_name', 'value']]
    if not uc.empty:
        uc.insert(0, 'file', name)
        overall.append(uc)

out = pd.concat(rows, ignore_index=True)
out.to_csv(WORK + 'out/counts.csv', index=False)
pd.concat(overall).to_csv(WORK + 'out/use_case_overall.csv', index=False)

ls = pd.read_csv(WORK + 'inputs/full_labelset.tsv', sep='\t',
                 usecols=['O*NET-SOC Code', 'Task ID', 'Task'])
low = set(ls.Task.str.lower())
# The usage clusters follow the Economic Index's own O*NET task list (a later version).
# Clusters with no exact lower-cased statement in full_labelset.tsv are dropped (the plan's
# join stop of 5 percent trips at about 18 percent; the adviser kept the exact join on
# 2026-12-09 because every labelset statement reachable through code and task id is 0 in
# the authors' task_penetration.csv). out/join_unmatched.csv makes this checkable.
on = pd.read_csv(HF + 'release_2025_09_15/data/intermediate/onet_task_statements.csv',
                 usecols=['O*NET-SOC Code', 'Task ID', 'Task'])
on['statement'] = on.Task.str.lower()
br = on.merge(ls, on=['O*NET-SOC Code', 'Task ID'], how='inner', suffixes=('_aei', '_ls'))
br = br.groupby('statement').agg(labelset_statement=('Task_ls', lambda x: ' || '.join(sorted(set(x))))).reset_index()
tp = pd.read_csv(HF + 'labor_market_impacts/task_penetration.csv').drop_duplicates('task')
tpl = tp.set_index('task').penetration
br['labelset_penetration'] = br.labelset_statement.map(
    lambda x: ' || '.join(str(tpl.get(t)) for t in x.split(' || ')))
um = []
for name in FILES:
    o = out[(out.file == name) & out['count'].notna()]
    real = o[~o.statement.isin(['none', 'not_classified'])]
    miss = real[~real.statement.isin(low)]
    print(f'{name}: clusters {len(real)} (excl. none, not_classified), no statement {len(miss)} '
          f'({100 * len(miss) / len(real):.2f}%), their count {miss["count"].sum():,.0f} '
          f'({100 * miss["count"].sum() / real["count"].sum():.1f}% of counts)')
    um.append(miss[['file', 'statement', 'count']])
um = pd.concat(um).merge(br, on='statement', how='left')
um.to_csv(WORK + 'out/join_unmatched.csv', index=False)
reached = um[um.labelset_statement.notna()]
vals = [float(v) for x in reached.labelset_penetration for v in x.split(' || ')]
print(f'unmatched rows {len(um)}, reached through code and task id {len(reached)} '
      f'({reached.statement.nunique()} distinct), positive authors\' value among them: {sum(v > 0 for v in vals)}')
