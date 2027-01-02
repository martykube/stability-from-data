"""Extra checks on sweep 2. Run: .venv/bin/python bench/sweep2_checks.py"""
import json, os
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
T = {r['name']: r for r in json.load(open(os.path.join(H, 'truth', 'dysts_fixed_points.json')))}
d = pd.read_csv(os.path.join(H, '..', 'results', 'sweep2.csv'))
d['found'] = d.found.astype(str) == 'True'
d['ok10'], d['ok25'] = d.found & (d.eig_rel_max < .10), d.found & (d.eig_rel_max < .25)
rng = np.random.default_rng(0)

def lam(s, f):
    p = T[s]['fixed_points'][f]; e = np.array(p['eig_re']) + 1j * np.array(p['eig_im'])
    c = abs(e.imag) > 1e-9 * abs(e).max()
    return abs(e[~c]).max() if (~c).any() else np.nan, abs(e[c]).max() if c.any() else np.nan, (~c).sum(), c.sum()

def ci(g):  # bootstrap over systems
    i = rng.integers(0, len(g), (4000, len(g)))
    return np.percentile(g[i, 0].sum(1) / g[i, 1].sum(1), [2.5, 97.5]).round(3)

L = {k: lam(*k) for k in d[['system', 'fp']].drop_duplicates().itertuples(index=False, name=None)}
d['lr'], d['lc'], d['nr'], d['nc'] = zip(*[L[k] for k in zip(d.system, d.fp)])
f = d[d.found & (d.nr == 1) & (d.nc == 2) & d.real_rel.notna() & d.cplx_rel.notna()]
print('1. 3-D saddle-foci, points:', f.groupby(['system', 'fp']).ngroups, '- share of estimates where the real eigenvalue is worse (mean over systems)')
for e, x in f.groupby('estimator'):
    for lab, w in (('relative', x.real_rel > x.cplx_rel), ('absolute', x.real_rel * x.lr > x.cplx_rel * x.lc)):
        m = w.groupby(x.system).mean().to_numpy(); print(f'  {e:20s} {lab} {m.mean():.2f}', ci(np.c_[m, np.ones(len(m))]))
print('\n2. k120 minus k30, ok10, paired')
p = d.pivot_table(index=['system', 'fp', 'noise', 'spp', 'seed'], columns='estimator', values='ok10').astype(float).reset_index()
for n, x in p.groupby('noise'):
    g = (x['sg-ols-gauss-k120'] - x['sg-ols-gauss-k30']).groupby(x.system).agg(['sum', 'count']).to_numpy()
    print(f'  noise {n}: {g[:, 0].sum() / g[:, 1].sum():+.3f}', ci(g))
print('\n3. ok25 by distance to the attractor')
d['db'] = pd.cut(d.dist, [0, .05, .15, .5])
print(d.pivot_table(index=['estimator', 'noise'], columns='db', values='ok25', observed=True).round(2))
print('\n4. mean estimates returned beyond the true number of fixed points (lower bound on spurious ones)')
x = d.drop_duplicates(['system', 'estimator', 'noise', 'spp', 'seed']).copy()
x['excess'] = (x.n_found - x.system.map(lambda s: T[s]['n_fixed_points'])).clip(lower=0)
print(x.pivot_table(index='estimator', columns='noise', values='excess').round(1))
