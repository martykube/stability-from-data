"""The full-state models run on a delay embedding of ONE signal, as they would on the wild data (laser, ECG, ENSO).
55 3-D development systems, first coordinate only, same records as the full-state checks (spp 100, 400 periods,
seed 3), embedded with the frozen rule (m 3, lag 0.25 tau0: bench/embed_rule.py). Truth in delay space is the first
coordinate repeated 3 times; eigenvalues are coordinate-free, so they carry over unchanged.
Every model uses its frozen settings (bench/FROZEN_METHODS.md), with nothing retuned for the embedding:
  LQN            : as the full-state 'true record' readout (stride 4, last 7500 samples)
  SINDy          : degree 3, threshold 0.01, on the same samples
  RKNet          : stride 5, width 32, 150 epochs, 3 models, on the full-rate embedding
  reservoir      : Kobayashi with 1 % training noise; readouts 'pieces' (LQN) and 'free run SINDy'
Noise 0 / 1 %. -> results/embed_models_check.csv, summary .txt"""
import os, sys, csv, warnings, itertools, time
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
from scoring import score_run, share
from estimators.local import embed
from estimators.sindy import SINDy
from estimators.reservoir import fit
from embed_rule import tau0
from short_forecast_check import lqn_pieces
warnings.filterwarnings('ignore')
B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}
NAMES = sorted({r['system'] for r in B if r['dim'] == '3'} - held_out())
OUT = os.environ.get('OUT', '../results/embed_models_check.csv'); SPP, STRIDE, H, PIECE, M, LAGF = 100, 4, 7500, 25, 3, .25
ORDER = ['LQN', 'SINDy', 'RKNet', 'reservoir pieces', 'reservoir free run SINDy']


def job(a):
    name, z = a; out = []; t0 = time.time()
    try:
        ds = observe(name, noise=z, samples_per_period=SPP, n_periods=400, seed=3); dt = ds.dt
        y = ds.Y[:, 0]; T0 = tau0(y); lag = max(1, round(LAGF * T0)); E = embed(y, M, lag)
        Es = E[::STRIDE][-H:]; dts = dt * STRIDE; ts = np.arange(len(Es)) * dts; sd = Es.std(0)
        truth = [(np.full(M, p['y'][0]), np.array(p['eig'], complex)) for p in ds.fixed_points]
        runs = {}
        def attempt(key, f):
            try: runs[key] = f()
            except Exception as ex: print(name, z, key, 'FAILED', repr(ex), flush=True); runs[key] = []
        attempt('LQN', lambda: lqn_pieces(Es, dts, None))
        attempt('SINDy', lambda: SINDy(ts, Es).candidates())
        def rk():
            from estimators.rknet import RKNet
            m = RKNet(np.arange(len(E)) * dt, E, stride=5, width=32, epochs=150, n_models=3, seed=0)
            return [(c[0], c[1], c[2]) for c in m.candidates()]
        attempt('RKNet', rk)
        vt, sig, R = fit(E, max(1, round(.15 * SPP)))
        F, _ = R.free(R.r, H * STRIDE); F = F[::STRIDE]; ok = np.isfinite(F).all() and F.std(0).min() > 1e-6 * sd.min()
        attempt('reservoir free run SINDy', lambda: SINDy(np.arange(len(F)) * dts, F).candidates() if ok else [])
        def pieces():
            i0 = (len(E[::STRIDE]) - H) * STRIDE; starts = [i0 + j * PIECE * STRIDE for j in range(H // PIECE)]
            S = R.driven_states(E, starts)
            P = np.concatenate([R.free(S[s], PIECE * STRIDE)[0][::STRIDE] for s in starts])
            return lqn_pieces(P, dts, PIECE) if np.isfinite(P).all() else []
        attempt('reservoir pieces', pieces)
        for src in ORDER:
            rows, cnt = score_run(runs.get(src, []), truth, sd)
            for r in rows:
                if (name, r['point']) in FAIR:
                    out.append(dict(system=name, noise=z, source=src, point=r['point'], found=r['found'], worst=r['worst'], type_ok=r['type_ok'],
                                    loc=r['loc'], false=cnt['false'], lag=lag, tau0=T0, sig=sig, valid=vt,
                                    free_std=float((F.std(0) / sd).min()), seconds=time.time() - t0))
    except Exception as ex: print(name, z, 'FAILED', repr(ex), flush=True)
    print(name, z, f'{time.time() - t0:.0f} s', flush=True)
    return out


def summary():
    d = pd.read_csv(OUT); lines = []
    d['source'] = pd.Categorical(d.source, ORDER, ordered=True)
    for (z, src), q in d.groupby(['noise', 'source'], observed=True):
        a, lo, hi = share(q.found & (q.worst < .1), q.system); f = share(q.found, q.system)[0]; t = share(q.found & q.type_ok.astype(bool), q.system)[0]
        lines.append(f'noise {z:.0%}  {src:25s} found {f:4.0%}  type right {t:4.0%}  all within 10% {a:4.0%} [{lo:.0%}-{hi:.0%}]'
                     f'  median worst {q[q.found].worst.median():6.1%}  false/record {q.groupby("system").false.first().mean():.1f}')
    txt = '\n'.join(lines); open(OUT.replace('.csv', '.txt'), 'w').write(txt + '\n'); print(txt)


if __name__ == '__main__':
    if '--summary' in sys.argv: summary(); sys.exit()
    names = NAMES[:int(os.environ['FIRST'])] if 'FIRST' in os.environ else NAMES
    jobs = list(itertools.product(names, (0., .01)))
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', os.cpu_count()))) as ex:
        d = pd.DataFrame(sum(ex.map(job, jobs, chunksize=1), []))
    d.to_csv(OUT, index=False); summary()
