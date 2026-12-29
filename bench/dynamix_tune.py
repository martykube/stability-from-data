"""Tune and characterize DynaMix (estimators/dynamix.py) on the 59 DEVELOPMENT systems, full state, noise
0 / 1 / 3 %, 300 turns, 100 samples per period, seed 3. Grid (logged here as the tuning budget, same effort as the
other methods): stride 1 / 4 x context 512 / 2000. Each run keeps every slow point up to residual 1.0 x the median
step and both eigenvalue rules ('slowest', 'observed'), so Marty's open decisions (threshold, rule) are scored
after the fact from one run: thresholds 0.05 / 0.1 / 0.2 / 0.5. Gate noise off (decision 3 is a separate run).
-> results/dynamix_tune.csv, summary results/dynamix_tune.txt."""
import os, sys, itertools, warnings, time
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import csv, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
from estimators.dynamix import DynaMixFP
from scoring import score_run, share
warnings.filterwarnings('ignore')
B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}
NAMES = sorted({r['system'] for r in B} - held_out())
GRID = list(itertools.product((1, 4), (512, 2000))); NOISE = (0., .01, .03)
RULES = ('slowest', 'observed'); THRESH = (.05, .1, .2, .5); OUT = '../results/dynamix_tune.csv'


def job(a):
    name, z, (stride, context) = a; out = []
    try:
        ds = observe(name, noise=z, samples_per_period=100, n_periods=300, seed=3); t0 = time.time()
        if ds.Y.shape[1] != 3: return out
        m = DynaMixFP(ds.t, ds.Y, context=context, stride=stride, n_windows=3)
        C = m.candidates(slow_frac=1.0, select=list(RULES)); sec = time.time() - t0
        T = [(np.array(p['y']), np.array(p['eig'], complex)) for p in ds.fixed_points]
        for ri, rule in enumerate(RULES):
            for th in THRESH:
                cc = [(c[0], c[1], c[2][ri]) for c in C if c[4] < th]
                rows, cnt = score_run(cc, T, ds.Y.std(0))
                for r in rows:
                    if (name, r['point']) in FAIR:
                        out.append(dict(system=name, noise=z, stride=stride, context=context, rule=rule, thresh=th,
                                        point=r['point'], found=r['found'], worst=r['worst'], growth=r['growth'],
                                        type_ok=r['type_ok'], loc=r['loc'], false=cnt['false'], seconds=sec))
    except Exception as ex: print(name, z, stride, context, 'FAILED', ex, flush=True)
    return out


def summary():
    d = pd.read_csv(OUT); lines = []
    for z, g in d.groupby('noise'):
        lines.append(f'noise {z:.0%}')
        for (s, c, r, th), q in g.groupby(['stride', 'context', 'rule', 'thresh']):
            a, lo, hi = share(q.found & (q.worst < .1), q.system)
            lines.append(f'   stride {s} context {c:4d} {r:8s} res<{th:<4}  found {q.found.mean():4.0%}  all within 10% {a:4.0%} [{lo:.0%}-{hi:.0%}]'
                         f'  type ok {q.type_ok.mean():4.0%}  median worst {q.worst.median():6.1%}  false/record {q.groupby("system").false.first().mean():.1f}')
    txt = '\n'.join(lines); open('../results/dynamix_tune.txt', 'w').write(txt + '\n'); print(txt)


if __name__ == '__main__':
    if '--summary' in sys.argv: summary(); sys.exit()
    J = list(itertools.product(NAMES, NOISE, GRID))
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', os.cpu_count()))) as ex: d = pd.DataFrame(sum(ex.map(job, J), []))
    d.to_csv(OUT, index=False); summary()
