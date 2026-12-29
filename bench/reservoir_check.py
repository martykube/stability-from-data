"""Kobayashi reservoir (bench/estimators/reservoir.py) on the 55 3-D development systems, read four ways, all on the
same records as the pretrained checks (spp 100, 400 periods, seed 3; LQN at stride 4, 25 samples a turn, last 7500):
  exact        : Newton on the closed-loop reservoir map; the 3 slowest eigenvalues (as DynaMix's slow points)
  free run     : LQN on a 300-turn free run from the end of training (as the pretrained trajectory readout)
  pieces       : LQN on one-turn forecasts, each from the reservoir driven by the true record up to the piece
                 (as short_forecast_check.py; derivatives inside pieces)
  free run SINDy: the paper's own route (a cubic fit to the model's trajectory), done with the frozen SINDy
The reservoir is trained per record (first 80 %), so it sees the record it is scored on, like LQN and SINDy and
unlike the pretrained models. Noise 0 / 1 %. -> results/reservoir_check.csv, summary .txt
Default training noise is the frozen 1 % (TN in estimators/reservoir.py); results/reservoir_check.csv was made at 0.
Training-noise check: TRAIN_NOISE=0.003,0.01 NOISE=0 OUT=../results/reservoir_trainnoise.csv adds that much Gaussian
noise (in std units) to the reservoir's driving inputs during training only; the records themselves stay clean."""
import os, sys, csv, warnings, itertools, time
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
from scoring import score_run, share
from estimators.reservoir import fit
from estimators.sindy import SINDy
from short_forecast_check import lqn_pieces
warnings.filterwarnings('ignore')
B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}
NAMES = sorted({r['system'] for r in B if r['dim'] == '3'} - held_out())
OUT = os.environ.get('OUT', '../results/reservoir_check.csv'); SPP, STRIDE, H, PIECE = 100, 4, 7500, 25


def job(a):
    name, z, tn = a; out = []; t0 = time.time()
    try:
        ds = observe(name, noise=z, samples_per_period=SPP, n_periods=400, seed=3); Y = ds.Y; dt = ds.dt
        Ys = Y[::STRIDE]; dts = dt * STRIDE; sd = Ys.std(0); truth = [(np.array(p['y']), np.array(p['eig'], complex)) for p in ds.fixed_points]
        lag = max(1, round(.15 * SPP)); vt, sig, R = fit(Y, lag, tn=tn)
        runs = {'true record': (lqn_pieces(Ys[-H:], dts, None))}
        try: runs['exact'] = R.fixed_points(Y[:int(.8 * len(Y))], dt)
        except Exception: runs['exact'] = []
        F, _ = R.free(R.r, H * STRIDE); F = F[::STRIDE]
        ok = np.isfinite(F).all() and F.std(0).min() > 1e-6 * sd.min()
        runs['free run'] = lqn_pieces(F, dts, None) if ok else []
        try: runs['free run SINDy'] = SINDy(np.arange(len(F)) * dts, F).candidates() if ok else []
        except Exception: runs['free run SINDy'] = []
        i0 = (len(Ys) - H) * STRIDE; starts = [i0 + j * PIECE * STRIDE for j in range(H // PIECE)]
        S = R.driven_states(Y, starts)
        P = np.concatenate([R.free(S[s], PIECE * STRIDE)[0][::STRIDE] for s in starts])
        runs['pieces'] = lqn_pieces(P, dts, PIECE) if np.isfinite(P).all() else []
        for src, C in runs.items():
            rows, cnt = score_run(C, truth, sd)
            for r in rows:
                if (name, r['point']) in FAIR:
                    out.append(dict(system=name, noise=z, train_noise=tn, source=src, point=r['point'], found=r['found'], worst=r['worst'], type_ok=r['type_ok'],
                                    loc=r['loc'], false=cnt['false'], sig=sig, valid=vt, free_std=float((F.std(0) / sd).min()), seconds=time.time() - t0))
    except Exception as ex: print(name, z, 'FAILED', repr(ex), flush=True)
    print(name, z, tn, f'{time.time() - t0:.0f} s', flush=True)
    return out


def summary():
    d = pd.read_csv(OUT); lines = []
    if 'train_noise' not in d: d['train_noise'] = 0.0
    for (z, tn, src), q in d.groupby(['noise', 'train_noise', 'source'], sort=False):
        a, lo, hi = share(q.found & (q.worst < .1), q.system); f = share(q.found, q.system)[0]; t = share(q.found & q.type_ok.astype(bool), q.system)[0]
        lines.append(f'noise {z:.0%}  train noise {tn:.1%}  {src:15s} found {f:4.0%}  type right {t:4.0%}  all within 10% {a:4.0%} [{lo:.0%}-{hi:.0%}]'
                     f'  median worst {q[q.found].worst.median():6.1%}  false/record {q.groupby("system").false.first().mean():.1f}')
    g = d.groupby(['system', 'noise']).first()
    lines.append(f'free run collapsed (std < 0.2 of the record) on {(g.free_std < .2).mean():.0%} of records; sig picked: {g.sig.value_counts().to_dict()}')
    txt = '\n'.join(lines); open(OUT.replace('.csv', '.txt'), 'w').write(txt + '\n'); print(txt)


if __name__ == '__main__':
    if '--summary' in sys.argv: summary(); sys.exit()
    names = NAMES[:int(os.environ['FIRST'])] if 'FIRST' in os.environ else NAMES
    nz = [float(x) for x in os.environ.get('NOISE', '0,0.01').split(',')]
    tns = [float(x) for x in os.environ.get('TRAIN_NOISE', '0.01').split(',')]
    jobs = list(itertools.product(names, nz, tns))
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', os.cpu_count()))) as ex:
        d = pd.DataFrame(sum(ex.map(job, jobs, chunksize=1), []))
    d.to_csv(OUT, index=False); summary()
