"""Summarise a sweep CSV. Run: .venv/bin/python bench/analyse_sweep.py results/sweep2.csv

Medians over *found* points alone flatter a method that only finds the easy ones, so the headline number is
'success': the share of ALL benchmark points found with every eigenvalue within 10 / 25 %. Intervals are
bootstrap 95 % over systems (points in one system, and seeds, are not independent)."""
import json, os, sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr

H = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(sys.argv[1])
d['found'] = d.found.astype(str) == 'True'
d['ok10'] = d.found & (d.eig_rel_max < 0.10)
d['ok25'] = d.found & (d.eig_rel_max < 0.25)
T = {r['name']: r for r in json.load(open(os.path.join(H, 'truth', 'dysts_fixed_points.json')))}


def stiffness(s, fp):
    p = T[s]['fixed_points'][fp]; m = np.abs(np.array(p['eig_re']) + 1j * np.array(p['eig_im']))
    return m.max() / m.min()


keys = d[['system', 'fp']].drop_duplicates()
st = {(s, f): stiffness(s, f) for s, f in keys.itertuples(index=False)}
d['stiff'] = [st[k] for k in zip(d.system, d.fp)]


def boot(x, col, n=1000, rng=np.random.default_rng(0)):
    g = x.groupby('system')[col].agg(['sum', 'count']).to_numpy(float)
    i = rng.integers(0, len(g), (n, len(g)))
    return np.percentile(g[i, 0].sum(1) / g[i, 1].sum(1), [2.5, 97.5])


print(f'{len(d)} rows, {d.system.nunique()} systems, {len(keys)} points, seeds {sorted(d.seed.unique())}, errors {d.error.notna().sum()}')
print('\nOverall, all conditions pooled')
for e, x in d.groupby('estimator'):
    lo, hi = boot(x, 'ok10')
    print(f'  {e:20s} found {x.found.mean():.2f}  ok10 {x.ok10.mean():.3f} [{lo:.3f}, {hi:.3f}]  ok25 {x.ok25.mean():.3f}')
for col in ('ok10', 'ok25', 'found'):
    print(f'\n{col}: share of all points, by estimator and noise (rows) x samples per period (cols)')
    print(d.pivot_table(index=['estimator', 'noise'], columns='spp', values=col).round(2).to_string())

print('\nReal vs complex eigenvalue, paired within the same estimate (saddle-foci, found)')
f = d[d.found & d.real_rel.notna() & d.cplx_rel.notna()]
for (e, n), x in f.groupby(['estimator', 'noise']):
    print(f'  {e:20s} noise {n:<5} real {x.real_rel.median():.3f}  complex {x.cplx_rel.median():.3f}  real worse in {(x.real_rel > x.cplx_rel).mean():.2f}')

print('\nWhat predicts error (Spearman with worst-eigenvalue error, one value per point)')
for (e, n), x in d[d.found].groupby(['estimator', 'noise']):
    m = x.groupby(['system', 'fp'])[['eig_rel_max', 'stiff', 'dist']].median()
    print(f'  {e:20s} noise {n:<5} stiffness {spearmanr(m.stiff, m.eig_rel_max)[0]:+.2f}  distance {spearmanr(m.dist, m.eig_rel_max)[0]:+.2f}')

print('\nSeed repeatability: share of point/condition pairs where both seeds agree on ok25')
p = d.pivot_table(index=['estimator', 'system', 'fp', 'noise', 'spp'], columns='seed', values='ok25', aggfunc='first').dropna()
if p.shape[1] > 1: print((p.iloc[:, 0] == p.iloc[:, 1]).groupby('estimator').mean().round(3).to_string())
b = d.groupby(['system', 'fp']).ok10.any()
print(f'\nHard set: {(~b).sum()} of {len(b)} points never get every eigenvalue within 10 %')
