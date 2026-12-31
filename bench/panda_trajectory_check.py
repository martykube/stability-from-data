"""Panda (Lai, Bao & Gilpin, ICLR 2026; code github.com/abao1999/panda, MIT, used from an external checkout ~/ext/panda
in its own venv; weights Hugging Face GilpinLab/panda-72M) read the same way as DynaMix in dynamix_trajectory_check.py:
Panda generates a long trajectory; our classical full-state LQN pipeline (detector + k rule) then reads fixed points
and eigenvalues off it, exactly as off a measured record. Matched reference: the same LQN on the TRUE record at the
same sampling and length. If LQN does well on the true record but badly on Panda's, Panda itself lacks the
stability information; if both do badly, the comparison says nothing.
Per system (55 3-D development systems), noise 0 / 1 %: context = 512 points at stride 4 (25 samples a turn), Panda's
published pipeline (predict, sliding_context), forecast H = 7500 points (300 turns); reference = the true record at
stride 4, last 7500 points. LQN at 25 samples a turn: derivative window 5, Theiler gap 7, k 480, 40 starts, >= 3 votes.
Scored in the true record's std units against the truth (flow eigenvalues, so dt = 4 x the record's step).
-> results/panda_trajectory_check.csv, summary .txt"""
import os, sys, csv, warnings, itertools
import pinned
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
from estimators.local import Local
from scan import find_candidates
from scoring import score_run, share
from krule import pick_k
warnings.filterwarnings('ignore')
pinned.use('panda')
MODEL = os.environ.get('PANDA_MODEL', 'GilpinLab/panda-72M')
B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}
NAMES = sorted({r['system'] for r in B if r['dim'] == '3'} - held_out())
OUT = '../results/panda_trajectory_check.csv'; STRIDE, CTX, H, WIN, GAP, K0 = 4, 512, 7500, 5, 7, 480


def lqn(Y, dt):
    t = np.arange(len(Y)) * dt; C = [c for c in find_candidates(Y, dt, WIN, K0, GAP, 40, 0, settle='hover') if c[1] >= 3]; K = []
    if not C: return K
    base = Local(t, Y, k=K0, theiler=GAP, weight='gauss', fit='quad', deriv='both', window=WIN, settle='hover')
    for p, v in C:
        k = pick_k(t, Y, p, WIN, GAP, est=base)
        e = Local(t, Y, k=k, theiler=GAP, weight='gauss', fit='quad', deriv='both', window=WIN, settle='hover')
        r = e.iterate(p); q = r[0] if r is not None else p
        K.append((q, v, np.linalg.eigvals(e.fit_affine(q)[0])))
    return K


CACHE = '../results/panda_cache'


def make(a):
    name, z = a
    ds = observe(name, noise=z, samples_per_period=100, n_periods=400, seed=3); Y = ds.Y[::STRIDE]
    if len(Y) < CTX + H: return
    T = [(p['y'], p['eig']) for p in ds.fixed_points]
    np.savez(f'{CACHE}/{name}_{z}.npz', ctx=Y[-(CTX + H):-H], ref=Y[-H:], sd=Y.std(0), dt=ds.dt * STRIDE,
             ty=np.array([t[0] for t in T], float), te=np.array([t[1] for t in T], complex))


def forecast(a):
    name, z = a; f_in = f'{CACHE}/{name}_{z}.npz'; f_out = f_in.replace('.npz', '.panda.npy')
    if not os.path.exists(f_in) or os.path.exists(f_out): return
    try:
        import torch; torch.set_num_threads(int(os.environ.get('TORCH_THREADS', '1')))
        from panda.patchtst.pipeline import PatchTSTPipeline
        ctx = np.load(f_in)['ctx']
        pinned.seed_panda()
        f = PatchTSTPipeline.from_pretrained(mode='predict', pretrain_path=MODEL, revision=None if 'PANDA_MODEL' in os.environ else pinned.PANDA_HF[1], device_map='cpu')
        with torch.no_grad():
            P = f.predict(torch.tensor(ctx, dtype=torch.float32), H, limit_prediction_length=False, sliding_context=True)
        np.save(f_out, np.asarray(P.squeeze().cpu().numpy(), float).reshape(-1, ctx.shape[1])[:H])   # whole patches -> H
    except Exception as ex: print(name, z, 'FORECAST FAILED', ex, flush=True)


def job(a):
    name, z = a; out = []; f_in = f'{CACHE}/{name}_{z}.npz'
    if not os.path.exists(f_in): print(name, z, 'NO RECORD', flush=True); return out
    try:
        r = np.load(f_in); dt, sd = float(r['dt']), r['sd']; truth = list(zip(r['ty'], r['te']))
        fp = f_in.replace('.npz', '.panda.npy'); P = np.load(fp) if os.path.exists(fp) else np.full_like(r['ref'], np.nan)
        for src, R in (('true record', r['ref']), ('Panda trajectory', P)):
            if not np.isfinite(R).all() or R.std(0).min() < 1e-6 * sd.min():
                rows, cnt = score_run([], truth, sd)
            else: rows, cnt = score_run(lqn(R, dt), truth, sd)
            for row in rows:
                if (name, row['point']) in FAIR:
                    out.append(dict(system=name, noise=z, source=src, point=row['point'], found=row['found'], worst=row['worst'],
                                    type_ok=row['type_ok'], loc=row['loc'], false=cnt['false']))
    except Exception as ex: print(name, z, 'FAILED', ex, flush=True)
    return out


def summary():
    d = pd.read_csv(OUT); lines = []
    for (z, src), q in d.groupby(['noise', 'source'], sort=False):
        a, lo, hi = share(q.found & (q.worst < .1), q.system); f = share(q.found, q.system)[0]; t = share(q.found & q.type_ok.astype(bool), q.system)[0]
        lines.append(f'noise {z:.0%}  LQN on {src:19s} found {f:4.0%}  type right {t:4.0%}  all within 10% {a:4.0%} [{lo:.0%}-{hi:.0%}]'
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
        else:
            d = pd.DataFrame(sum(ex.map(job, jobs), [])); d.to_csv(OUT, index=False); summary()
