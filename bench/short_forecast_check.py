"""Third readout for the pretrained forecasters (Marty, 2026-12-28): use them only where they are good, a short way ahead.
The true record (stride 4, 25 samples a turn, last 7500 points, as in dynamix_ / panda_trajectory_check.py) is cut into
pieces of h samples. Each piece is replaced by the model's forecast of it, made from the TRUE history just before it
(DynaMix: 2000 points of context, as before; Panda: 512, its maximum), so the model never runs far from real states.
LQN then reads the stitched record. Derivatives are taken inside each piece only (the sliding cubic drops window // 2
samples at each end of a piece), so every position and velocity LQN sees is the model's.
Control: the same cutting applied to the true record ('true pieces'), so what the cutting itself costs is not charged to
the model; plus the uncut true record, as in the other checks. h = 10 and 25 (0.4 and 1 turn).
Steps (each model in its own venv): make -> forecast-dynamix (main venv) and forecast-panda (Panda venv) -> score.
Records and forecasts in ../results/short_cache/ (not in git). -> results/short_forecast_check.csv, summary .txt"""
import os, sys, csv, warnings, itertools
import pinned
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
from scoring import score_run, share
warnings.filterwarnings('ignore')
B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}
NAMES = sorted({r['system'] for r in B if r['dim'] == '3'} - held_out())
OUT = '../results/short_forecast_check.csv'; CACHE = '../results/short_cache'
STRIDE, CTX, H, HS = 4, 2000, 7500, (10, 25)
CTX_MODEL = {'dynamix': 2000, 'panda': 512}


def make(a):
    name, z = a
    ds = observe(name, noise=z, samples_per_period=100, n_periods=400, seed=3); Y = ds.Y[::STRIDE]
    if len(Y) < CTX + H: return
    np.savez(f'{CACHE}/{name}_{z}.npz', Y=Y[-(CTX + H):], sd=Y.std(0), dt=ds.dt * STRIDE,
             ty=np.array([p['y'] for p in ds.fixed_points], float), te=np.array([p['eig'] for p in ds.fixed_points], complex))


def contexts(Y, h, n):
    """Context windows (true history, n points) ending at the start of each piece of the last H points."""
    return np.stack([Y[CTX + j - n:CTX + j] for j in range(0, H, h)])


def forecast(a, model):
    name, z = a; f_in = f'{CACHE}/{name}_{z}.npz'
    if not os.path.exists(f_in): return
    import torch; torch.set_num_threads(int(os.environ.get('TORCH_THREADS', '1')))
    Y = np.load(f_in)['Y']
    for h in HS:
        f_out = f_in.replace('.npz', f'.{model}.h{h}.npy')
        if os.path.exists(f_out): continue
        try:
            C = contexts(Y, h, CTX_MODEL[model])
            if model == 'panda':
                sys.path.insert(0, os.path.expanduser('~/ext/panda'))
                from panda.patchtst.pipeline import PatchTSTPipeline
                pinned.seed_panda()
                f = PatchTSTPipeline.from_pretrained(mode='predict', **pinned.PANDA, device_map='cpu')
                with torch.no_grad():
                    P = f.predict(torch.tensor(C, dtype=torch.float32), h, limit_prediction_length=False)
                P = np.asarray(P.cpu().numpy(), float).reshape(len(C), -1, Y.shape[1])[:, :h]
            else:
                sys.path.insert(0, os.path.expanduser('~/ext/DynaMix-python/src'))
                from dynamix.utilities.utilities import load_hf_model
                from dynamix.model.forecaster import DynaMixForecaster
                f = DynaMixForecaster(pinned.dynamix())
                with torch.no_grad():
                    torch.manual_seed(pinned.SEED); P = f.forecast(torch.tensor(C.transpose(1, 0, 2), dtype=torch.float32), h, preprocessing_method='pos_embedding', standardize=True)
                P = np.asarray(P.cpu().numpy(), float).transpose(1, 0, 2)
            np.save(f_out, P)
        except Exception as ex: print(name, z, model, h, 'FORECAST FAILED', ex, flush=True)


def lqn_pieces(R, dt, seg):
    """LQN as in dynamix_trajectory_check.lqn, with derivatives taken inside pieces of seg samples (seg=None: uncut)."""
    import estimators.local as L
    from scipy.signal import savgol_filter
    orig = L.derivative
    def cut(t, Y, order=2, spp=None, window=None):
        if order != 'both' or seg is None: return orig(t, Y, order, spp, window)
        h = np.median(np.diff(t)); e = window // 2; n = len(Y) // seg * seg
        S = Y[:n].reshape(-1, seg, Y.shape[1])
        out = [np.concatenate([savgol_filter(s, window, 3, deriv=j, delta=h, axis=0)[e:-e] for s in S]) for j in (0, 1)]
        return out[0], out[1], h
    L.derivative = cut
    try:
        from dynamix_trajectory_check import lqn
        return lqn(R, dt)
    finally: L.derivative = orig


def job(a):
    name, z = a; out = []; f_in = f'{CACHE}/{name}_{z}.npz'
    if not os.path.exists(f_in): print(name, z, 'NO RECORD', flush=True); return out
    r = np.load(f_in); Y, dt, sd = r['Y'], float(r['dt']), r['sd']; truth = list(zip(r['ty'], r['te'])); ref = Y[CTX:]
    runs = [('true record', 0, ref, None)] + [(f'true pieces', h, ref, h) for h in HS]
    for m, h in itertools.product(CTX_MODEL, HS):
        fp = f_in.replace('.npz', f'.{m}.h{h}.npy')
        runs.append((f'{m} pieces', h, np.load(fp).reshape(-1, Y.shape[1]) if os.path.exists(fp) else None, h))
    for src, h, R, seg in runs:
        try:
            ok = R is not None and np.isfinite(R).all() and R.std(0).min() > 1e-6 * sd.min()
            rows, cnt = score_run(lqn_pieces(R, dt, seg) if ok else [], truth, sd)
        except Exception as ex: print(name, z, src, h, 'FAILED', ex, flush=True); rows, cnt = score_run([], truth, sd)
        for row in rows:
            if (name, row['point']) in FAIR:
                out.append(dict(system=name, noise=z, source=src, h=h, point=row['point'], found=row['found'], worst=row['worst'],
                                type_ok=row['type_ok'], loc=row['loc'], false=cnt['false']))
    return out


def summary():
    d = pd.read_csv(OUT); lines = []
    for (z, src, h), q in d.groupby(['noise', 'source', 'h'], sort=False):
        a, lo, hi = share(q.found & (q.worst < .1), q.system); f = share(q.found, q.system)[0]; t = share(q.found & q.type_ok.astype(bool), q.system)[0]
        lines.append(f'noise {z:.0%}  {src:14s} h {h:2d}  found {f:4.0%}  type right {t:4.0%}  all within 10% {a:4.0%} [{lo:.0%}-{hi:.0%}]'
                     f'  median worst {q[q.found].worst.median():6.1%}  false/record {q.groupby("system").false.first().mean():.1f}')
    txt = '\n'.join(lines); open(OUT.replace('.csv', '.txt'), 'w').write(txt + '\n'); print(txt)


if __name__ == '__main__':
    if '--summary' in sys.argv: summary(); sys.exit()
    names = NAMES[:int(os.environ['FIRST'])] if 'FIRST' in os.environ else NAMES
    jobs = list(itertools.product(names, (0., .01))); step = sys.argv[1] if len(sys.argv) > 1 else 'score'
    os.makedirs(CACHE, exist_ok=True)
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', os.cpu_count()))) as ex:
        if step == 'make': list(ex.map(make, jobs))
        elif step.startswith('forecast-'): list(ex.map(forecast, jobs, itertools.repeat(step.split('-')[1])))
        else: d = pd.DataFrame(sum(ex.map(job, jobs), [])); d.to_csv(OUT, index=False); summary()
