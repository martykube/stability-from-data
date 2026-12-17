"""So's method on recordings: a small logged settings search on DEVELOPMENT systems. Same 8 systems and records as notebooks/scoring.ipynb section 7.
Writes results/so-flow-tune.csv. Location piles within the 3 tallest count as candidates."""
import os, csv, itertools, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
from estimators.local import derivative
from estimators.so import transform, piles
from scoring import score_run
warnings.filterwarnings('ignore'); B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}
NAMES = sorted({r['system'] for r in B if r['dim'] == '3'} - held_out())[:8]
def job(a):
    name, z, lag, M, kap = a; ds = observe(name, noise=z, samples_per_period=100, n_periods=300, seed=3); Z = derivative(ds.t, ds.Y, 'both', 100, 13)[0]
    L, n, S0 = transform(Z, lag, kap, 60, np.random.default_rng(1), M, 25, 3000); C = piles(Z, L, n, S0, lag * ds.dt, top=3)
    rows, q = score_run(C, [(np.array(p['y']), np.array(p['eig'], complex)) for p in ds.fixed_points], ds.Y.std(0)); rows = [r for r in rows if (name, r['point']) in FAIR]
    return dict(system=name, noise=z, lag=lag, M=M, kappa=kap, fair=len(rows), found=sum(r['found'] for r in rows), good=sum(r['found'] and r['worst'] < .1 for r in rows), false=q['false'], first_real=bool(C) and score_run(C[:1], [(np.array(p['y']), np.array(p['eig'], complex)) for p in ds.fixed_points], ds.Y.std(0))[1]['real'])
if __name__ == '__main__':
    J = list(itertools.product(NAMES, (0., .01), (1, 3, 10), ('successive', 60, 240), (.03, .1, .3, 1.)))
    with ProcessPoolExecutor(8) as ex: d = pd.DataFrame(ex.map(job, J))
    d.to_csv('../results/so-flow-tune.csv', index=False)
    for z in (0., .01):
        g = d[d.noise == z].groupby(['lag', 'M', 'kappa'])[['fair', 'found', 'good', 'false', 'first_real']].sum().sort_values(['found', 'good'], ascending=False); print(f'noise {z}: best 8 of {len(g)} settings'); print(g.head(8).to_string())
    g = d.groupby(['lag', 'M', 'kappa'])[['fair', 'found', 'good', 'false', 'first_real']].sum().sort_values(['found', 'good'], ascending=False); print('both noise levels together'); print(g.head(8).to_string())
