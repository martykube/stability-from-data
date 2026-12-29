"""SINDy on the 55 3-D development systems: the same records, sampling and scoring as the DynaMix trajectory check
(spp 100, 400 periods, seed 3, stride 4 -> 25 samples a turn, last 7500 points), noise 0 / 1 / 3 %, grid over
library degree and STLSQ threshold. -> results/sindy_tune.csv, summary .txt"""
import os, sys, csv, warnings, itertools, time
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
from estimators.sindy import SINDy
from scoring import score_run, share
warnings.filterwarnings('ignore')
B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}
NAMES = sorted({r['system'] for r in B if r['dim'] == '3'} - held_out())
OUT = '../results/sindy_tune.csv'; STRIDE, H = 4, 7500
DEGREES, THRESH, NOISE = (2, 3), (0.01, 0.05, 0.1, 0.2), (0., .01, .03)


def job(a):
    name, z = a; out = []
    try:
        ds = observe(name, noise=z, samples_per_period=100, n_periods=400, seed=3); Y = ds.Y[::STRIDE][-H:]; dt = ds.dt * STRIDE
        t = np.arange(len(Y)) * dt; sd = Y.std(0)
        truth = [(np.array(p['y']), np.array(p['eig'], complex)) for p in ds.fixed_points]
        for deg, th in itertools.product(DEGREES, THRESH):
            t0 = time.time()
            try: C = SINDy(t, Y, degree=deg, threshold=th).candidates()
            except Exception: C = []
            rows, cnt = score_run(C, truth, sd)
            for r in rows:
                if (name, r['point']) in FAIR:
                    out.append(dict(system=name, noise=z, degree=deg, thresh=th, point=r['point'], found=r['found'], worst=r['worst'],
                                    type_ok=r['type_ok'], loc=r['loc'], false=cnt['false'], seconds=time.time() - t0))
    except Exception as ex: print(name, z, 'FAILED', ex, flush=True)
    return out


def summary():
    d = pd.read_csv(OUT); lines = []
    for z, qz in d.groupby('noise'):
        lines.append(f'noise {z:.0%}')
        for (deg, th), q in qz.groupby(['degree', 'thresh']):
            a, lo, hi = share(q.found & (q.worst < .1), q.system); f = share(q.found, q.system)[0]; t = share(q.found & q.type_ok.astype(bool), q.system)[0]
            lines.append(f'   degree {deg} thresh {th:<5} found {f:4.0%}  type right {t:4.0%}  all within 10% {a:4.0%} [{lo:.0%}-{hi:.0%}]'
                         f'  median worst {q[q.found].worst.median():6.1%}  false/record {q.groupby("system").false.first().mean():.1f}')
    txt = '\n'.join(lines); open(OUT.replace('.csv', '.txt'), 'w').write(txt + '\n'); print(txt)


if __name__ == '__main__':
    if '--summary' in sys.argv: summary(); sys.exit()
    names = NAMES[:int(os.environ['FIRST'])] if 'FIRST' in os.environ else NAMES
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', os.cpu_count()))) as ex:
        d = pd.DataFrame(sum(ex.map(job, list(itertools.product(names, NOISE))), []))
    d.to_csv(OUT, index=False); summary()
