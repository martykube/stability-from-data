"""So's method (estimators/so.py), freeze item 3: least-squares slopes, tuned on all 3-D DEVELOPMENT systems, full
state, noise 0 / 1 / 3 %, 300 turns, 100 samples per period, seed 3 (the same records as the other methods).
Stage A (the tuning budget, logged): lag 3 / 10 samples x least-squares neighbours M 30 / 60 / 120 x kappa 0.003 /
0.01 / 0.03 / 0.1, with 60 random matrices. Stage B, the kappa / matrix-count check: at the 3 best stage-A settings,
60 -> 20 and 200 random matrices. Location piles within the 3 tallest count as candidates (as before).
-> results/so_tune.csv, summary results/so_tune.txt.   Run: WORKERS=32 python so_tune.py [--stage B] [--summary]"""
import os, sys, csv, itertools, warnings, time
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
from estimators.local import derivative
from estimators.so import transform, piles
from scoring import score_run, share
warnings.filterwarnings('ignore')
B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}
NAMES = sorted({r['system'] for r in B if r['dim'] == '3'} - held_out())
NOISE = (0., .01, .03); OUT = '../results/so_tune.csv'
STAGE_A = list(itertools.product((3, 10), (30, 60, 120), (.003, .01, .03, .1), (60,)))


def job(a):
    name, z, (lag, M, kap, nr) = a; out = []
    try:
        ds = observe(name, noise=z, samples_per_period=100, n_periods=300, seed=3); t0 = time.time()
        Z = derivative(ds.t, ds.Y, 'both', 100, 13)[0]
        L, n, S0 = transform(Z, lag, kap, nr, np.random.default_rng(1), M, 25, 2000)
        C = piles(Z, L, n, S0, lag * ds.dt, top=3)
        rows, cnt = score_run(C, [(np.array(p['y']), np.array(p['eig'], complex)) for p in ds.fixed_points], ds.Y.std(0))
        sec = time.time() - t0
        for r in rows:
            if (name, r['point']) in FAIR:
                out.append(dict(system=name, noise=z, lag=lag, M=M, kappa=kap, n_rand=nr, point=r['point'], found=r['found'],
                                worst=r['worst'], growth=r['growth'], type_ok=r['type_ok'], loc=r['loc'], false=cnt['false'], seconds=sec))
    except Exception as ex: print(name, z, lag, M, kap, nr, 'FAILED', ex, flush=True)
    return out


def summary():
    d = pd.read_csv(OUT); lines = []
    for z, g in d.groupby('noise'):
        lines.append(f'noise {z:.0%}')
        for (l, M, k, nr), q in g.groupby(['lag', 'M', 'kappa', 'n_rand']):
            a, lo, hi = share(q.found & (q.worst < .1), q.system)
            lines.append(f'   lag {l:2d} M {M:3d} kappa {k:<5} matrices {nr:3d}  found {q.found.mean():4.0%}  all within 10% {a:4.0%} [{lo:.0%}-{hi:.0%}]'
                         f'  type ok {q.type_ok.mean():4.0%}  median worst {q.worst.median():6.1%}  false/record {q.groupby("system").false.first().mean():.1f}  {q.seconds.median():.0f} s')
    txt = '\n'.join(lines); open('../results/so_tune.txt', 'w').write(txt + '\n'); print(txt)


def best3():
    """The 3 best stage-A settings: most fixed points with every eigenvalue within 10 %, pooled over noise levels."""
    d = pd.read_csv(OUT); d = d[d.n_rand == 60]
    g = d.assign(good=d.found & (d.worst < .1)).groupby(['lag', 'M', 'kappa']).agg(good=('good', 'mean'), found=('found', 'mean'))
    return list(g.sort_values(['good', 'found'], ascending=False).index[:3])


if __name__ == '__main__':
    if '--summary' in sys.argv: summary(); sys.exit()
    if '--stage' in sys.argv and sys.argv[sys.argv.index('--stage') + 1] == 'B':
        G = [(l, M, k, nr) for (l, M, k) in best3() for nr in (20, 200)]; prev = pd.read_csv(OUT)
    else: G = STAGE_A; prev = None
    J = list(itertools.product(NAMES, NOISE, G))
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', os.cpu_count()))) as ex: d = pd.DataFrame(sum(ex.map(job, J), []))
    if prev is not None: d = pd.concat([prev, d], ignore_index=True)
    d.to_csv(OUT, index=False); summary()
