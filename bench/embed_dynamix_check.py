"""Development check (Marty, 2026-12-30): can the pretrained model DynaMix run on ONE signal, as on the wild data?
Method 12 (DynaMix short forecasts, read by LQN) at its frozen settings, nothing retuned, fed the frozen delay
embedding of the first coordinate instead of the full state, exactly as the comparison methods in
embed_models_check.py are: 55 3-D development systems, spp 100, 400 periods, seed 3, embedding m 3, lag 0.25 tau0
(bench/embed_rule.py) at full rate, then stride 4 (25 samples a turn), last 2000 + 7500 points. DynaMix gets its own
preprocessing (pos_embedding, standardize) on the 3-D embedded record, 2000 points of true history before each
1-turn (25-sample) piece; LQN reads the stitched pieces. Truth in delay space is the first coordinate repeated 3
times; eigenvalues carry over unchanged.
Controls on the same embedded record: the uncut record ('true record') and the same cutting ('true pieces').
Compare with the full-state row 12 in results/short_forecast_check.txt (13 % / 10 % within 10 % at 0 / 1 % noise).
Steps: make -> forecast -> score. Cache in ../results/embed_dynamix_cache/ (not in git).
-> results/embed_dynamix_check.csv, summary .txt
MODE=raw: DynaMix reads the single signal itself (its own pos_embedding builds the extra dimensions; nothing of ours).
Each piece is forecast 25 + 2 lag samples ahead in 1-D, then embedded, keeping the last 25, so every coordinate LQN sees
is DynaMix's. The lag is rounded to the stride-4 grid (lag_s = max(1, round(lag / 4))); the controls use the same
embedding. -> results/embed_dynamix_raw_check.csv, summary .txt"""
import os, sys, csv, warnings, itertools
import pinned
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
from scoring import score_run, share
from estimators.local import embed
from embed_rule import tau0
from short_forecast_check import lqn_pieces
warnings.filterwarnings('ignore')
B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}
NAMES = sorted({r['system'] for r in B if r['dim'] == '3'} - held_out())
RAW = os.environ.get('MODE') == 'raw'
OUT = f"../results/embed_dynamix{'_raw' if RAW else ''}_check.csv"; CACHE = f"../results/embed_dynamix{'_raw' if RAW else ''}_cache"
SPP, STRIDE, CTX, H, PIECE, M, LAGF = 100, 4, 2000, 7500, 25, 3, .25


def make(a):
    name, z = a
    ds = observe(name, noise=z, samples_per_period=SPP, n_periods=400, seed=3)
    y = ds.Y[:, 0]; T0 = tau0(y); lag = max(1, round(LAGF * T0))
    if RAW:
        ls = max(1, round(lag / STRIDE)); y1 = y[::STRIDE][-(CTX + H + 2 * ls):]; E = embed(y1, M, ls)
        extra = dict(y1=y1, ls=ls)   # E[i] is the state at y1 index i + 2 ls
    else: E = embed(y, M, lag)[::STRIDE]; extra = {}
    if len(E) < (H if RAW else CTX + H): print(name, z, 'TOO SHORT', len(E), flush=True); return
    np.savez(f'{CACHE}/{name}_{z}.npz', Y=E[-(CTX + H):], sd=E[-H:].std(0), dt=ds.dt * STRIDE, lag=lag, **extra,
             ty=np.array([np.full(M, p['y'][0]) for p in ds.fixed_points], float),
             te=np.array([p['eig'] for p in ds.fixed_points], complex))


def forecast(a):
    name, z = a; f_in = f'{CACHE}/{name}_{z}.npz'; f_out = f_in.replace('.npz', '.dynamix.npy')
    if not os.path.exists(f_in) or os.path.exists(f_out): return
    import torch; torch.set_num_threads(int(os.environ.get('TORCH_THREADS', '1')))
    pinned.use('dynamix')
    from dynamix.model.forecaster import DynaMixForecaster
    try:
        r = np.load(f_in); f = DynaMixForecaster(pinned.dynamix())
        if RAW:
            y1, ls = r['y1'], int(r['ls']); hor = PIECE + 2 * ls
            # y1 has 2 ls extra history: piece j covers states at y1 indices 2 ls + CTX + j .. + 24; its forecast
            # starts 2 ls earlier, at CTX + j, from the CTX true points before it
            C = np.stack([y1[j:CTX + j] for j in range(0, H, PIECE)])[:, :, None]
            with torch.no_grad():
                torch.manual_seed(pinned.SEED); P = f.forecast(torch.tensor(C.transpose(1, 0, 2), dtype=torch.float32), hor, preprocessing_method='pos_embedding', standardize=True)
            P = np.asarray(P.cpu().numpy(), float).transpose(1, 0, 2)[:, :hor, 0]
            P = np.stack([embed(p, M, ls)[-PIECE:] for p in P])
        else:
            Y = r['Y']; C = np.stack([Y[CTX + j - CTX:CTX + j] for j in range(0, H, PIECE)])
            with torch.no_grad():
                torch.manual_seed(pinned.SEED); P = f.forecast(torch.tensor(C.transpose(1, 0, 2), dtype=torch.float32), PIECE, preprocessing_method='pos_embedding', standardize=True)
            P = np.asarray(P.cpu().numpy(), float).transpose(1, 0, 2)
        np.save(f_out, P)
    except Exception as ex: print(name, z, 'FORECAST FAILED', ex, flush=True)
    print(name, z, 'forecast done', flush=True)


def job(a):
    name, z = a; out = []; f_in = f'{CACHE}/{name}_{z}.npz'
    if not os.path.exists(f_in): print(name, z, 'NO RECORD', flush=True); return out
    r = np.load(f_in); Y, dt, sd = r['Y'], float(r['dt']), r['sd']; truth = list(zip(r['ty'], r['te'])); ref = Y[-H:]
    fp = f_in.replace('.npz', '.dynamix.npy')
    runs = [('true record', ref, None), ('true pieces', ref, PIECE),
            ('dynamix pieces', np.load(fp).reshape(-1, Y.shape[1]) if os.path.exists(fp) else None, PIECE)]
    for src, R, seg in runs:
        try:
            ok = R is not None and np.isfinite(R).all() and R.std(0).min() > 1e-6 * sd.min()
            rows, cnt = score_run(lqn_pieces(R, dt, seg) if ok else [], truth, sd)
        except Exception as ex: print(name, z, src, 'FAILED', ex, flush=True); rows, cnt = score_run([], truth, sd)
        for row in rows:
            if (name, row['point']) in FAIR:
                out.append(dict(system=name, noise=z, source=src, point=row['point'], found=row['found'], worst=row['worst'],
                                type_ok=row['type_ok'], loc=row['loc'], false=cnt['false'], lag=int(r['lag'])))
    return out


def summary():
    d = pd.read_csv(OUT); lines = []
    # a system that produced no rows would leave the denominator and raise the score: stop instead (failure rule)
    want = len(NAMES[:int(os.environ['FIRST'])] if 'FIRST' in os.environ else NAMES); got = d.system.nunique()
    if got != want: sys.exit(f'{OUT}: {got} systems scored, {want} expected; a missing system must count as misses')
    for (z, src), q in d.groupby(['noise', 'source'], sort=False):
        a, lo, hi = share(q.found & (q.worst < .1), q.system); f = share(q.found, q.system)[0]; t = share(q.found & q.type_ok.astype(bool), q.system)[0]
        lines.append(f'noise {z:.0%}  {src:14s}  found {f:4.0%}  type right {t:4.0%}  all within 10% {a:4.0%} [{lo:.0%}-{hi:.0%}]'
                     f'  median worst {q[q.found].worst.median():6.1%}  false/record {q.groupby("system").false.first().mean():.1f}')
    txt = '\n'.join(lines); open(OUT.replace('.csv', '.txt'), 'w').write(txt + '\n'); print(txt)


if __name__ == '__main__':
    if '--summary' in sys.argv: summary(); sys.exit()
    names = NAMES[:int(os.environ['FIRST'])] if 'FIRST' in os.environ else NAMES
    jobs = list(itertools.product(names, (0., .01))); step = sys.argv[1] if len(sys.argv) > 1 else 'score'
    os.makedirs(CACHE, exist_ok=True)
    pinned.check_cache(CACHE, step)
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', os.cpu_count()))) as ex:
        if step == 'make': list(ex.map(make, jobs))
        elif step == 'forecast': list(ex.map(forecast, jobs))
        else: d = pd.DataFrame(sum(ex.map(job, jobs), [])); d.to_csv(OUT, index=False); summary()
