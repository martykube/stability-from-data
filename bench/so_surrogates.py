"""So with its own significance filter, all 59 DEVELOPMENT systems, same records as rematch.py. -> results/so-surrogates.{csv,txt}
Surrogates: amplitude-adjusted Fourier copies of the record (same random phases in every channel, so cross-correlations survive), same smoothing and settings.
Filters: 'global' = pile taller than the tallest pile in all N surrogates; 'local' = more landings at that place than in any of the N surrogates (closest to So's ratio); 'both'."""
import os, itertools, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe
from rematch import NAMES, FAIR
from estimators.local import derivative
from estimators.so import transform, piles
from scoring import score_run, share
warnings.filterwarnings('ignore'); N = 20; RAD = .1
def surrogate(Y, rng):
    n = len(Y); G = np.sort(rng.standard_normal((n, Y.shape[1])), 0); r = Y.argsort(0).argsort(0); X = np.take_along_axis(G, r, 0)
    ph = rng.uniform(0, 2 * np.pi, n // 2 + 1); ph[0] = 0
    if n % 2 == 0: ph[-1] = 0
    S = np.fft.irfft(np.fft.rfft(X, axis=0) * np.exp(1j * ph)[:, None], n, axis=0); return np.take_along_axis(np.sort(Y, 0), S.argsort(0).argsort(0), 0)
def job(a):
    name, z, seed = a; ds = observe(name, noise=z, samples_per_period=100, n_periods=300, seed=seed); sd = ds.Y.std(0); T = [(np.array(p['y']), np.array(p['eig'], complex)) for p in ds.fixed_points]
    def land(Y, s): Z = derivative(ds.t, Y, 'both', 100, 13)[0]; return (Z, *transform(Z, 3, .03, 60, np.random.default_rng(s), 60, 25, 2000))
    Z, L, n, S0 = land(ds.Y, 1); C = piles(Z, L, n, S0, 3 * ds.dt, top=8); s = Z.std(0); rng = np.random.default_rng(100 + seed); G = []; H = []
    for q in range(N):
        Zq, Lq, nq, Sq = land(surrogate(ds.Y, rng), 1); c = piles(Zq, Lq, nq, Sq, 3 * ds.dt, top=1); G.append(c[0][1] if c else 0.)
        F = (Lq / s).reshape(-1, len(s)); H.append([(np.linalg.norm(F - p / s, axis=1) < RAD).mean() for p, _, _ in C])
    H = np.array(H).reshape(N, -1); g = [c[1] > max(G) for c in C]; l = [c[1] > H[:, i].max() for i, c in enumerate(C)]; out = []
    for m, keep in (('none', [True] * len(C)), ('global', g), ('local', l), ('both', [x and y for x, y in zip(g, l)])):
        rows, q = score_run([c for c, k in zip(C, keep) if k], T, sd)
        out += [dict(system=name, noise=z, seed=seed, filter=m, false=q['false'] if j == 0 else 0, **r) for j, r in enumerate([r for r in rows if (name, r['point']) in FAIR])]
    return out
if __name__ == '__main__':
    with ProcessPoolExecutor(10) as ex: d = pd.DataFrame(sum(ex.map(job, itertools.product(NAMES, (0., .01, .03), (3, 4))), []))
    d.to_csv('../results/so-surrogates.csv', index=False); d['good'] = d.found & (d.worst < .1)
    for (z, m), g in d.groupby(['noise', 'filter']):
        print(f'noise {z:.0%}  {m:7s} ' + '  '.join(f'{l} {a:4.0%} [{b:.0%}-{c:.0%}]' for l, (a, b, c) in ((l, share(g[c], g.system)) for l, c in (('found', 'found'), ('all within 10%', 'good')))) + f'  false/run {g.false.sum() / g.groupby(["system", "seed"]).ngroups:.2f}')
