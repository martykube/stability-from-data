"""TISEAN upo against LQN and So on all 59 DEVELOPMENT systems, every method marked on the FIRST COORDINATE only. -> results/upo-rematch.{csv,txt}
upo sees one signal; LQN and So see the full state and are then cut down to the first coordinate, so they have more information. Found = within 0.2 std in that coordinate.
chance = share of fair points hit by the same number of candidates drawn at random from the signal. Settings: the best for location (step 10, m 5, v .1) and for growth (25, 3, .2) in upo_tune.py; LQN and So as in rematch.py."""
import itertools, os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe
from rematch import NAMES, FAIR
from scan import find_candidates
from scoring import share
from estimators.local import derivative
from estimators.so import transform, piles
from estimators.tisean_upo import upo
def job(a):
    name, z, seed = a; ds = observe(name, noise=z, samples_per_period=100, n_periods=300, seed=seed); x = ds.Y[:, 0]; sd = x.std(); M = {}
    for lab, s in (('upo location', (10, 5, .1)), ('upo growth', (25, 3, .2))): M[lab] = [(c[0], c[2]) for c in upo(x, ds.dt, *s) if c[1] < .01]
    M['LQN full state'] = [(c[0][0], max(np.real(c[2]))) for c in find_candidates(ds.Y, ds.dt, 13, 480, 25, 40, 0, settle='hover', eig=True) if c[1] >= 3]
    Z = derivative(ds.t, ds.Y, 'both', 100, 13)[0]; L, n, S0 = transform(Z, 3, .03, 60, np.random.default_rng(1), 60, 25, 2000); C = piles(Z, L, n, S0, 3 * ds.dt, top=8)
    M['So full state .6'] = [(c[0][0], max(np.real(c[2]))) for c in C if c[1] >= .6 * C[0][1]]
    T = [(p['y'][0], max(np.real(p['eig']))) for p in ds.fixed_points]; tx = np.array([t[0] for t in T]); out = []
    for m, K in M.items():
        X = np.array([k[0] for k in K]); fa = sum(abs(tx - q).min() > .2 * sd for q in X); R = np.random.default_rng(0).choice(x, (500, max(len(X), 1))); first = True
        for j, (p, g) in enumerate(T):
            if (name, j) not in FAIR: continue
            f = bool(len(X) and abs(X - p).min() < .2 * sd); gr = K[abs(X - p).argmin()][1] if f else np.nan
            out.append(dict(system=name, noise=z, seed=seed, method=m, point=j, found=f, growth=bool(f and abs(gr - g) < .1 * abs(g)), unstable=bool(f and g > 0 and gr > 0), truly_unstable=g > 0, chance=(abs(R - p) < .2 * sd).any(1).mean() if len(X) else 0., false=fa if first else 0)); first = False
    return out
if __name__ == '__main__':
    with ProcessPoolExecutor(8) as ex: d = pd.DataFrame(sum(ex.map(job, itertools.product(NAMES, (0., .01, .03), (3, 4))), []))
    d.to_csv('../results/upo-rematch.csv', index=False)
    for (z, m), g in d.groupby(['noise', 'method']):
        f, lo, hi = share(g.found, g.system); r = share(g.growth, g.system)
        print(f'noise {z:.0%}  {m:17s} found {f:4.0%} [{lo:.0%}-{hi:.0%}] (chance {g.chance.mean():.0%})  growth within 10% {r[0]:4.0%} [{r[1]:.0%}-{r[2]:.0%}]  called unstable {g.unstable.sum() / g.truly_unstable.sum():4.0%}  false/run {g.false.sum() / g.groupby(["system", "seed"]).ngroups:.2f}')
