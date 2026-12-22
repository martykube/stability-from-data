"""k rule, second pass (DEVELOPMENT systems only): adds k 3840/7680 (results/k_rule_long.csv) to the first pass,
widens the noise factor c, and tries a hybrid (plateau on short records, radius rule on long ones; record length is
something the data show). Scored on the points the first pass scored, so the comparison is like for like.
Same score as k_rule_analyse.py. -> results/k_rule_summary2.csv"""
import json, numpy as np, pandas as pd
from scoring import share
from k_rule_analyse import plateau_pick, radius_pick, summarise, KEY

a = pd.read_csv('../results/k_rule.csv'); b = pd.read_csv('../results/k_rule_long.csv')
d = pd.concat([a, b], ignore_index=True)
keys = set(map(tuple, a[KEY].values)); d = d[[tuple(r) in keys for r in d[KEY].values]].reset_index(drop=True)
d['ev'] = d.eig.map(lambda s: np.array([complex(x, y) for x, y in json.loads(s)]))
G = d.groupby(KEY); out = []
summarise(d[d.k == 480], 'fixed 480', out)
summarise(d.loc[G.worst.idxmin()], 'best (hindsight)', out)
P = {k: plateau_pick(g) for k, g in G}
summarise(d.loc[list(P.values())], 'plateau', out)
grid = {}
for rho0 in (.5, .75, 1., 1.25, 1.5, 2.):
    for c in (0., 50., 100., 200., 300., 400., 600., 800.):
        grid[(rho0, c)] = {k: radius_pick(g, rho0, c, add=True) for k, g in G}
score = lambda sel: (d.loc[list(sel.values())].worst < .1).mean()
(rho0, c) = max(grid, key=lambda q: score(grid[q])); R = grid[(rho0, c)]
summarise(d.loc[list(R.values())], f'radius {rho0:g} + {c:g} sigma', out)
best_h, best_v = None, -1
for turns_cut in (100, 300, 1000, 10**9):              # plateau below this record length, radius rule at or above
    sel = {k: (P[k] if k[2] < turns_cut else R[k]) for k in P}
    if score(sel) > best_v: best_h, best_v = turns_cut, score(sel)
H = {k: (P[k] if k[2] < best_h else R[k]) for k in P}
summarise(d.loc[list(H.values())], f'hybrid: plateau below {best_h} turns', out)
chosen = d.loc[list(R.values())].groupby(['noise', 'turns']).k.value_counts().unstack(fill_value=0)
X = pd.DataFrame(out); X.to_csv('../results/k_rule_summary2.csv', index=False)
print('pooled all-10% by (rho0, c), top 6:', sorted(((round(score(v), 3), q) for q, v in grid.items()), reverse=True)[:6], '\n')
for (z, t), q in X.groupby(['noise', 'turns']):
    print(f'noise {z:.0%}, {t} turns')
    for _, r in q.iterrows():
        print(f'   {r.rule:30s} all within 10% {r.all10:4.0%} [{r.lo:.0%}-{r.hi:.0%}]  growth {r.growth10:4.0%}  median worst {r.median_worst:6.1%}  (n {r.n})')
print('\nk chosen by the radius rule:\n', chosen.to_string())
