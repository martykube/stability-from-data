"""Independent check on the DynaMix stability result (suggested 2026-12-26): it does not use the slow-point readout.
DynaMix generates a long trajectory; our classical full-state LQN pipeline (detector + k rule) then reads fixed points
and eigenvalues off it, exactly as off a measured record. Matched reference: the same LQN on the TRUE record at the
same sampling and length. If LQN does well on the true record but badly on DynaMix's, DynaMix itself lacks the
stability information; if both do badly, the comparison says nothing.
Per system (55 3-D development systems), noise 0 / 1 %: context = 2000 points at stride 4 (25 samples a turn), the
published forecaster (pos_embedding, standardize), forecast H = 7500 points (300 turns); reference = the true record at
stride 4, last 7500 points. LQN at 25 samples a turn: derivative window 5, Theiler gap 7, k 480, 40 starts, >= 3 votes.
Scored in the true record's std units against the truth (flow eigenvalues, so dt = 4 x the record's step).
-> results/dynamix_trajectory_check.csv, summary .txt"""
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
pinned.use('dynamix')
B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}
NAMES = sorted({r['system'] for r in B if r['dim'] == '3'} - held_out())
OUT = '../results/dynamix_trajectory_check.csv'; STRIDE, CTX, H, WIN, GAP, K0 = 4, 2000, 7500, 5, 7, 480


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


def job(a):
    name, z = a; out = []
    try:
        import torch; torch.set_num_threads(1)
        from dynamix.model.forecaster import DynaMixForecaster
        ds = observe(name, noise=z, samples_per_period=100, n_periods=400, seed=3); Y = ds.Y[::STRIDE]; dt = ds.dt * STRIDE
        if len(Y) < CTX + H: return []
        ref, ctx = Y[-H:], Y[-(CTX + H):-H]
        f = DynaMixForecaster(pinned.dynamix())
        torch.manual_seed(pinned.SEED); P = np.asarray(f.forecast(torch.tensor(ctx, dtype=torch.float32), H, preprocessing_method='pos_embedding', standardize=True), float)
        truth = [(np.array(p['y']), np.array(p['eig'], complex)) for p in ds.fixed_points]; sd = Y.std(0)
        for src, R in (('true record', ref), ('DynaMix trajectory', P)):
            if not np.isfinite(R).all() or R.std(0).min() < 1e-6 * sd.min():
                rows, cnt = score_run([], truth, sd)
            else: rows, cnt = score_run(lqn(R, dt), truth, sd)
            for r in rows:
                if (name, r['point']) in FAIR:
                    out.append(dict(system=name, noise=z, source=src, point=r['point'], found=r['found'], worst=r['worst'],
                                    type_ok=r['type_ok'], loc=r['loc'], false=cnt['false']))
    except Exception as ex: print(name, z, 'FAILED', ex, flush=True)
    return out


def summary():
    d = pd.read_csv(OUT); lines = []
    # a system that produced no rows would leave the denominator and raise the score: stop instead (failure rule)
    want = len(NAMES[:int(os.environ['FIRST'])] if 'FIRST' in os.environ else NAMES); got = d.system.nunique()
    if got != want: sys.exit(f'{OUT}: {got} systems scored, {want} expected; a missing system must count as misses')
    for (z, src), q in d.groupby(['noise', 'source'], sort=False):
        a, lo, hi = share(q.found & (q.worst < .1), q.system); f = share(q.found, q.system)[0]; t = share(q.found & q.type_ok.astype(bool), q.system)[0]
        lines.append(f'noise {z:.0%}  LQN on {src:19s} found {f:4.0%}  type right {t:4.0%}  all within 10% {a:4.0%} [{lo:.0%}-{hi:.0%}]'
                     f'  median worst {q[q.found].worst.median():6.1%}  false/record {q.groupby("system").false.first().mean():.1f}')
    txt = '\n'.join(lines); open(OUT.replace('.csv', '.txt'), 'w').write(txt + '\n'); print(txt)


if __name__ == '__main__':
    if '--summary' in sys.argv: summary(); sys.exit()
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', os.cpu_count()))) as ex:
        d = pd.DataFrame(sum(ex.map(job, list(itertools.product(NAMES, (0., .01)))), []))
    d.to_csv(OUT, index=False); summary()
