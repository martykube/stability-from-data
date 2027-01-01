"""Score scan.py on the DEVELOPMENT systems: full state and one scalar (first coordinate, 3-D delays, 3-D systems only)."""
import os, warnings, multiprocessing as mp
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from protocol import observe, held_out
from estimators.local import embed
from scan import scan, period_samples, match
warnings.filterwarnings('ignore'); H = os.path.dirname(os.path.abspath(__file__)); B = pd.read_csv(os.path.join(H, 'truth', 'benchmark_set.csv')); B = B[~B.system.isin(held_out())]
def one(a):
    s, z, mode = a; ds = observe(s, noise=z, samples_per_period=100, n_periods=300, seed=3); b = list(B[B.system == s].fp); Y = ds.Y; X = [np.array(p['y']) for p in ds.fixed_points]
    if mode == 'scalar': Y = embed(Y[:, 0], 3, max(1, round(period_samples(Y[:, :1]) / 8))); X = [np.full(3, x[0]) for x in X]
    try: R = scan(Y, ds.dt, diagonal=mode == 'scalar')['candidates']
    except Exception as e: return [dict(system=s, noise=z, mode=mode, error=repr(e))], []
    sd = Y.std(0); c = []; f = [dict(system=s, noise=z, mode=mode, fp=j, rank=99, grade='-') for j in b]
    for n, r in enumerate(R, 1):
        d = [np.linalg.norm((np.array(r['x']) - x) / sd) for x in X]; j = int(np.argmin(d)); t = np.array(ds.fixed_points[j]['eig'], complex); real = d[j] < .2; e = np.array([complex(*v) for v in r['eig']])
        err = np.max(abs(match(t, e) - t) / abs(t)) if len(t) == len(e) else np.nan
        c.append(dict(system=s, noise=z, mode=mode, rank=n, grade=r['grade'], rates=r['rates'], real=real, kind_ok=real and r['kind'].split()[-1] == ds.fixed_points[j]['kind'].split('-')[-1] if 'unstable' in r['kind'] or 'stable' == r['kind'].split()[0] else real and r['kind'] == ds.fixed_points[j]['kind'], err=err, agree=r['kind_agreement']))
        for q in f:
            if real and q['fp'] == j and q['rank'] == 99: q.update(rank=n, grade=r['grade'])
    return c, f
if __name__ == '__main__':
    J = [(s, z, m) for s in sorted(B.system.unique()) for z in (0., .01, .03) for m in ('full', 'scalar') if m == 'full' or B[B.system == s].dim.iloc[0] == 3]
    with mp.Pool(8) as p: R = p.map(one, J, chunksize=1)
    c = pd.DataFrame(sum((r[0] for r in R), [])); f = pd.DataFrame(sum((r[1] for r in R), [])); c.to_csv(os.path.join(H, '..', 'results', 'scan-dev.csv'), index=False)
    if 'error' in c: print('errors', c.error.notna().sum(), c.error.dropna().unique()[:5]); c = c[c.error.isna()]
    for m in ('full', 'scalar'):
        for z in (0., .01, .03):
            a, b = c[(c['mode'] == m) & (c.noise == z)], f[(f['mode'] == m) & (f.noise == z)]; A = a[a.grade == 'A']; nd = b.system.nunique()
            print(f'{m:6s} noise {z}: {nd} systems, {len(b)} points | candidates/run {len(a)/nd:.1f} | found anywhere {(b["rank"] < 99).mean():.2f}, in top 3 {(b["rank"] <= 3).mean():.2f}, as A {(b.grade == "A").mean():.2f} | real share A/B/C ' + '/'.join(f'{a[a.grade == g].real.mean():.2f}' for g in 'ABC') + f' | A&real: type right {A[A.real].kind_ok.mean():.2f}')
            for g in ('good', 'rough', 'not reliable'): x = A[A.real & (A.rates == g)]; print(f'         rates "{g}": n {len(x)}, median worst error {x.err.median():.3f}, within 10% {(x.err < .1).mean():.2f}, within 40% {(x.err < .4).mean():.2f}, type right {x.kind_ok.mean():.2f}')
