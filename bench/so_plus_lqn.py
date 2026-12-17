"""Probe, DEVELOPMENT systems: So's piles locate, a local fit at the pile measures the eigenvalues. Also takes kappa to 0 (the last grid's best was its edge).
Same 8 systems as notebooks/scoring.ipynb, two noise seeds. 'steps' = LQN steps taken from the pile (0: fit where the pile is). -> results/so-plus-lqn.{csv,txt}"""
import os, itertools, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from so_flow_tune import NAMES, FAIR
from protocol import observe
from estimators.local import Local
from estimators.so import transform, piles
from scoring import score_run
warnings.filterwarnings('ignore')
def tally(C, T, sd, name):
    rows, q = score_run(C, T, sd); rows = [r for r in rows if (name, r['point']) in FAIR]; ok = [r for r in rows if r['found']]
    return dict(fair=len(rows), found=len(ok), good=sum(r['worst'] < .1 for r in ok), growth=sum(r['growth'] < .1 for r in ok), type=sum(r['type_ok'] for r in ok), false=q['false'], first_real=int(bool(C) and score_run(C[:1], T, sd)[1]['real']))
def job(a):
    name, z, seed, M, kap = a; ds = observe(name, noise=z, samples_per_period=100, n_periods=300, seed=seed); sd = ds.Y.std(0); T = [(np.array(p['y']), np.array(p['eig'], complex)) for p in ds.fixed_points]; out = []
    E = {k: Local(ds.t, ds.Y, k=k, weight='gauss', fit='quad', deriv='both', spp=100, window=13) for k in (120, 480)}; Z = E[120].P
    L, n, S0 = transform(Z, 3, kap, 60 if kap else 1, np.random.default_rng(1), M, 25, 2000); C = piles(Z, L, n, S0, 3 * ds.dt, top=3); base = dict(system=name, noise=z, seed=seed, M=M, kappa=kap)
    out.append(dict(base, eig='So', **tally(C, T, sd, name)))
    for k, e in E.items():
        for steps in (0, 2):
            H = []
            for p, v, _ in C:
                q = p
                for _ in range(steps):
                    A, b = e.fit_affine(q); new = np.linalg.solve(A, -b)
                    if np.linalg.norm((new - p) / sd) > .2: break          # a step may refine the pile, not leave it
                    q = new
                H.append((q, v, np.linalg.eigvals(e.fit_affine(q)[0])))
            out.append(dict(base, eig=f'LQN k{k} steps{steps}', **tally(H, T, sd, name)))
    if M == 60 and kap == .03:
        from scan import find_candidates
        for k in (240, 480): out.append(dict(base, eig=f'LQN alone k{k}', **tally(find_candidates(ds.Y, ds.dt, 13, k, 25, 40, 0, eig=True), T, sd, name)))
    return out
if __name__ == '__main__':
    J = list(itertools.product(NAMES, (0., .01, .03), (3, 4), (60, 240), (0., .01, .03)))
    with ProcessPoolExecutor(8) as ex: d = pd.DataFrame(sum(ex.map(job, J), []))
    d.to_csv('../results/so-plus-lqn.csv', index=False)
    print(d.groupby(['noise', 'eig', 'M', 'kappa'])[['fair', 'found', 'good', 'growth', 'type', 'false', 'first_real']].sum().to_string())
