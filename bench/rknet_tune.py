"""Tune the integrator-embedded network (estimators/rknet.py) on the 59 DEVELOPMENT systems, full state, noise
0 / 1 / 3 %, 300 turns, 100 samples per period, seed 3. Grid (12 settings, logged here as the tuning budget):
stride (RK4 step in samples) 2 / 5 / 10 x width 16 / 32 x epochs 60 / 150; depth 2, 3 networks per ensemble.
Fixed points from 40 data starts, >= 3 votes. -> results/rknet_tune.csv, summary results/rknet_tune.txt."""
import os, sys, itertools, warnings, time
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import csv, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
from estimators.rknet import RKNet
from scoring import score_run, share
warnings.filterwarnings('ignore')
B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}
NAMES = sorted({r['system'] for r in B} - held_out())
GRID = list(itertools.product((2, 5, 10), (16, 32), (60, 150))); NOISE = (0., .01, .03); OUT = '../results/rknet_tune.csv'


def job(a):
    name, z, (stride, width, epochs) = a; out = []
    try:
        ds = observe(name, noise=z, samples_per_period=100, n_periods=300, seed=3); t0 = time.time()
        m = RKNet(ds.t, ds.Y, stride=stride, width=width, epochs=epochs, n_models=3, seed=0)
        C = m.candidates(); T = [(np.array(p['y']), np.array(p['eig'], complex)) for p in ds.fixed_points]
        rows, cnt = score_run([(c[0], c[1], c[2]) for c in C], T, ds.Y.std(0)); sec = time.time() - t0
        for r in rows:
            if (name, r['point']) in FAIR:
                out.append(dict(system=name, noise=z, stride=stride, width=width, epochs=epochs, point=r['point'], found=r['found'],
                                worst=r['worst'], growth=r['growth'], type_ok=r['type_ok'], loc=r['loc'], false=cnt['false'],
                                loss=float(np.mean(m.loss)), seconds=sec))
    except Exception as ex: print(name, z, stride, width, epochs, 'FAILED', ex, flush=True)
    return out


def summary():
    d = pd.read_csv(OUT); lines = []
    for z, g in d.groupby('noise'):
        lines.append(f'noise {z:.0%}')
        for (s, w, e), q in g.groupby(['stride', 'width', 'epochs']):
            a, lo, hi = share(q.found & (q.worst < .1), q.system)
            lines.append(f'   stride {s:2d} width {w:2d} epochs {e:3d}  found {q.found.mean():4.0%}  all within 10% {a:4.0%} [{lo:.0%}-{hi:.0%}]'
                         f'  median worst {q.worst.median():6.1%}  false/record {q.groupby("system").false.first().mean():.1f}  {q.seconds.median():.0f} s')
    txt = '\n'.join(lines); open('../results/rknet_tune.txt', 'w').write(txt + '\n'); print(txt)


if __name__ == '__main__':
    if '--summary' in sys.argv: summary(); sys.exit()
    J = [(n, z, g) for g in GRID for z in NOISE for n in NAMES]
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', 12))) as ex: d = pd.DataFrame(sum(ex.map(job, J, chunksize=1), []))
    d.to_csv(OUT, index=False); summary()
