"""So vs LQN vs the pair, each at its best development settings, on all 59 DEVELOPMENT systems. -> results/rematch.{csv,txt}
LQN: both smoothed, k 480, hover, candidates with >= 3 votes of 40. So: kappa .03, 60 neighbours, lag 3, piles at least CUT of the tallest. Pair: So's piles, eigenvalues from LQN's fit."""
import os, itertools, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import csv, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
from estimators.local import Local
from estimators.so import transform, piles
from scan import find_candidates
from scoring import score_run, share
warnings.filterwarnings('ignore'); B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}; NAMES = sorted({r['system'] for r in B} - held_out())
def job(a):
    name, z, seed = a; ds = observe(name, noise=z, samples_per_period=100, n_periods=300, seed=seed); sd = ds.Y.std(0); T = [(np.array(p['y']), np.array(p['eig'], complex)) for p in ds.fixed_points]; M = {}
    for k in (120, 480): M[f'LQN k{k}'] = [c for c in find_candidates(ds.Y, ds.dt, 13, k, 25, 40, 0, settle='hover', eig=True) if c[1] >= 3]
    e = Local(ds.t, ds.Y, k=480, weight='gauss', fit='quad', deriv='both', spp=100, window=13); L, n, S0 = transform(e.P, 3, .03, 60, np.random.default_rng(1), 60, 25, 2000); C = piles(e.P, L, n, S0, 3 * ds.dt, top=8)
    for cut in (0., .3, .6):
        K = [c for c in C if c[1] >= cut * C[0][1]] if C else []; M[f'So cut {cut}'] = K; M[f'pair cut {cut}'] = [(p, v, np.linalg.eigvals(e.fit_affine(p)[0])) for p, v, _ in K]
    out = []
    for m, K in M.items():
        rows, q = score_run(K, T, sd)
        out += [dict(system=name, noise=z, seed=seed, method=m, false=q['false'] if j == 0 else 0, **r) for j, r in enumerate([r for r in rows if (name, r['point']) in FAIR])]
    return out
if __name__ == '__main__':
    with ProcessPoolExecutor(14) as ex: d = pd.DataFrame(sum(ex.map(job, itertools.product(NAMES, (0., .01, .03), (3, 4))), []))
    d.to_csv('../results/rematch.csv', index=False); d['good'] = d.found & (d.worst < .1); d['slow'] = d.found & (d.growth < .1)
    for (z, m), g in d.groupby(['noise', 'method']):
        print(f'noise {z:.0%}  {m:12s} ' + '  '.join(f'{lab} {a:4.0%} [{b:.0%}-{c:.0%}]' for lab, (a, b, c) in ((l, share(g[c], g.system)) for l, c in (('found', 'found'), ('type', 'type_ok'), ('all within 10%', 'good'), ('growth within 10%', 'slow')))) + f'  false/run {g.false.sum() / (g.groupby(["system", "seed"]).ngroups):.2f}')
