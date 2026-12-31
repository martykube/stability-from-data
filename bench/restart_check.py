"""Restarts near the fixed points (Marty, 2026-12-28): LQN is classical local analysis that needs data near the
fixed point; ask the learned models for that data.
  1. Where to look, without the answer: the patch detector (frozen settings, as dynamix_trajectory_check.lqn) on the
     true record (stride 4, 25 samples a turn, last 7500 points).
  2. Restarts: for each candidate, the M true passes closest to it (one per pass, passes >= 1 turn apart). Each
     restart starts H0 samples before the closest approach; the model forecasts a piece of h samples from the TRUE
     history up to there (DynaMix 2000 points of context, Panda 512; the reservoir driven by the true record).
  3. LQN reads the pieces (derivatives inside pieces only, as short_forecast_check.py).
Control: the true record cut at the same restarts ('true restarts'): what keeping only near-pass data does by itself.
Steps: make (main venv) -> forecast-dynamix, forecast-reservoir (main venv), forecast-panda (Panda venv) -> score.
Cache in ../results/restart_cache/ (not in git). -> results/restart_check.csv, summary .txt"""
import os, sys, csv, warnings, itertools, json
import pinned
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
from scoring import score_run, share
warnings.filterwarnings('ignore')
B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}
NAMES = sorted({r['system'] for r in B if r['dim'] == '3'} - held_out())
OUT = '../results/restart_check.csv'; CACHE = '../results/restart_cache'
STRIDE, CTX, H, WIN, GAP, K0 = 4, 2000, 7500, 5, 7, 480
PIECE, H0, M, SEP = 25, 12, 60, 25          # one turn, starting half a turn before the closest approach
CTX_MODEL = {'dynamix': 2000, 'panda': 512}


def make(a):
    name, z = a
    from scan import find_candidates
    ds = observe(name, noise=z, samples_per_period=100, n_periods=400, seed=3); Y = ds.Y[::STRIDE]
    if len(Y) < CTX + H: return
    ref = Y[CTX:]; dt = ds.dt * STRIDE; sd = ref.std(0)
    C = [p for p, v in find_candidates(ref, dt, WIN, K0, GAP, 40, 0, settle='hover') if v >= 3]
    starts = []
    for p in C:
        d = np.linalg.norm((ref - p) / sd, axis=1); taken = []
        for i in np.argsort(d):
            if len(taken) == M: break
            if i - H0 < 0 or i - H0 + PIECE > H or any(abs(i - j) < SEP for j in taken): continue
            taken.append(int(i))
        starts += [i - H0 for i in taken]
    np.savez(f'{CACHE}/{name}_{z}.npz', Y=Y[-(CTX + H):], sd=sd, dt=dt, cand=np.array(C, float).reshape(-1, Y.shape[1]),
             starts=np.array(sorted(starts), int), ty=np.array([p['y'] for p in ds.fixed_points], float),
             te=np.array([p['eig'] for p in ds.fixed_points], complex))


def forecast(a, model):
    name, z = a; f_in = f'{CACHE}/{name}_{z}.npz'; f_out = f_in.replace('.npz', f'.{model}.npy')
    if not os.path.exists(f_in) or os.path.exists(f_out): return
    r = np.load(f_in); Y, S = r['Y'], r['starts']
    if not len(S): np.save(f_out, np.zeros((0, PIECE, Y.shape[1]))); return
    try:
        if model == 'reservoir':
            from estimators.reservoir import fit
            ds = observe(name, noise=z, samples_per_period=100, n_periods=400, seed=3); Yr = ds.Y
            _, _, R = fit(Yr, 15); i0 = (len(Yr[::STRIDE]) - H) * STRIDE
            raw = [i0 + int(s) * STRIDE for s in S]; St = R.driven_states(Yr, raw)
            P = np.stack([R.free(St[q], PIECE * STRIDE)[0][::STRIDE] for q in raw])
        else:
            import torch; torch.set_num_threads(int(os.environ.get('TORCH_THREADS', '1')))
            C = np.stack([Y[CTX + s - CTX_MODEL[model]:CTX + s] for s in S])
            if model == 'panda':
                sys.path.insert(0, os.path.expanduser('~/ext/panda'))
                from panda.patchtst.pipeline import PatchTSTPipeline
                pinned.seed_panda()
                f = PatchTSTPipeline.from_pretrained(mode='predict', **pinned.PANDA, device_map='cpu')
                with torch.no_grad(): P = f.predict(torch.tensor(C, dtype=torch.float32), PIECE, limit_prediction_length=False)
                P = np.asarray(P.cpu().numpy(), float).reshape(len(C), -1, Y.shape[1])[:, :PIECE]
            else:
                sys.path.insert(0, os.path.expanduser('~/ext/DynaMix-python/src'))
                from dynamix.utilities.utilities import load_hf_model
                from dynamix.model.forecaster import DynaMixForecaster
                f = DynaMixForecaster(pinned.dynamix())
                with torch.no_grad():
                    torch.manual_seed(pinned.SEED); P = f.forecast(torch.tensor(C.transpose(1, 0, 2), dtype=torch.float32), PIECE, preprocessing_method='pos_embedding', standardize=True)
                P = np.asarray(P.cpu().numpy(), float).transpose(1, 0, 2)
        np.save(f_out, P)
    except Exception as ex: print(name, z, model, 'FORECAST FAILED', repr(ex), flush=True)


def job(a):
    from short_forecast_check import lqn_pieces
    name, z = a; out = []; f_in = f'{CACHE}/{name}_{z}.npz'
    if not os.path.exists(f_in): print(name, z, 'NO RECORD', flush=True); return out
    r = np.load(f_in); Y, dt, sd, S = r['Y'], float(r['dt']), r['sd'], r['starts']; truth = list(zip(r['ty'], r['te'])); ref = Y[CTX:]
    runs = [('true record', ref, None), ('true restarts', np.concatenate([ref[s:s + PIECE] for s in S]) if len(S) else None, PIECE)]
    for m in ('dynamix', 'panda', 'reservoir'):
        fp = f_in.replace('.npz', f'.{m}.npy')
        runs.append((f'{m} restarts', np.load(fp).reshape(-1, Y.shape[1]) if os.path.exists(fp) and len(S) else None, PIECE))
    for src, R, seg in runs:
        try:
            ok = R is not None and len(R) > 5 * PIECE and np.isfinite(R).all() and R.std(0).min() > 1e-6 * sd.min()
            rows, cnt = score_run(lqn_pieces(R, dt, seg) if ok else [], truth, sd)
        except Exception as ex: print(name, z, src, 'FAILED', repr(ex), flush=True); rows, cnt = score_run([], truth, sd)
        for row in rows:
            if (name, row['point']) in FAIR:
                out.append(dict(system=name, noise=z, source=src, point=row['point'], found=row['found'], worst=row['worst'],
                                type_ok=row['type_ok'], loc=row['loc'], false=cnt['false'], n_restarts=len(S)))
    return out


def summary():
    d = pd.read_csv(OUT); lines = []
    for (z, src), q in d.groupby(['noise', 'source'], sort=False):
        a, lo, hi = share(q.found & (q.worst < .1), q.system); f = share(q.found, q.system)[0]; t = share(q.found & q.type_ok.astype(bool), q.system)[0]
        lines.append(f'noise {z:.0%}  {src:18s} found {f:4.0%}  type right {t:4.0%}  all within 10% {a:4.0%} [{lo:.0%}-{hi:.0%}]'
                     f'  median worst {q[q.found].worst.median():6.1%}  false/record {q.groupby("system").false.first().mean():.1f}')
    lines.append(f'restarts per record: median {d.groupby(["system", "noise"]).n_restarts.first().median():.0f}')
    txt = '\n'.join(lines); open(OUT.replace('.csv', '.txt'), 'w').write(txt + '\n'); print(txt)


if __name__ == '__main__':
    if '--summary' in sys.argv: summary(); sys.exit()
    names = NAMES[:int(os.environ['FIRST'])] if 'FIRST' in os.environ else NAMES
    jobs = list(itertools.product(names, (0., .01))); step = sys.argv[1] if len(sys.argv) > 1 else 'score'
    os.makedirs(CACHE, exist_ok=True)
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', os.cpu_count()))) as ex:
        if step == 'make': list(ex.map(make, jobs, chunksize=1))
        elif step.startswith('forecast-'): list(ex.map(forecast, jobs, itertools.repeat(step.split('-')[1]), chunksize=1))
        else: d = pd.DataFrame(sum(ex.map(job, jobs, chunksize=1), [])); d.to_csv(OUT, index=False); summary()
