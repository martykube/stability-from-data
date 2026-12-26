"""Freeze item 4: the wild-data checks, tested on DEVELOPMENT systems before they are used on wild data.

The wild records are single signals, so the pipeline is the frozen single-signal one (item 2, as proposed): delay
embedding m = 3, lag 0.25 tau0 of the first coordinate; LQN detector (k 480, 40 starts, >= 3 votes), refit at the
k rule. A candidate fixed point COUNTS only if it passes both checks (scope-and-schedule.md, proposed 2026-12-26):

  surrogate check: its detector votes beat the strongest candidate of at least 19 of 20 IAAFT surrogates of the
      signal (same spectrum and value distribution, no determinism), run through the same detector;
  split-half check: the first and second halves of the record, analysed separately, each give a candidate within
      0.3 std of it, of the same stability type (signs of the eigenvalues' real parts).

Measured here, per noise level (0 / 1 / 3 %, 300 turns, 100 samples per period, seed 3):
  kept: share of TRUE fixed points found that pass both checks (want high);
  false kept: false candidates per record that pass both checks (want near 0);
  and each check alone, to see which does the work.
-> results/wild_checks.csv, summary .txt.   Run: WORKERS=32 python wild_checks.py [--summary]"""
import os, sys, csv, warnings, itertools
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
from estimators.local import Local, embed
from scan import find_candidates
from scoring import score_run, share
from krule import pick_k
from embed_rule import tau0
warnings.filterwarnings('ignore')
B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}
NAMES = sorted({r['system'] for r in B if r['dim'] == '3'} - held_out())
M, LAG_FRAC, WINDOW, GAP, K0, STARTS, VOTES = 3, .25, 13, 25, 480, 40, 3
N_SURR, NEED, AGREE = 20, 19, .3; OUT = '../results/wild_checks.csv'


def iaaft(y, rng, iters=100):
    """Iterative amplitude-adjusted Fourier transform surrogate (Schreiber & Schmitz 1996)."""
    amp = np.abs(np.fft.rfft(y)); srt = np.sort(y); s = rng.permutation(y)
    for _ in range(iters):
        S = np.fft.rfft(s); s = np.fft.irfft(amp * np.exp(1j * np.angle(S)), len(y))
        s = srt[np.argsort(np.argsort(s))]
    return s


def detect(y, dt, lag):
    Y = embed(y, M, lag); return Y, [c for c in find_candidates(Y, dt, WINDOW, K0, GAP, STARTS, 0, settle='hover') if c[1] >= VOTES]


def refine(Y, dt, C):
    t = np.arange(len(Y)) * dt; out = []
    if not C: return out
    base = Local(t, Y, k=K0, theiler=GAP, weight='gauss', fit='quad', deriv='both', window=WINDOW, settle='hover')
    for p, v in C:
        k = pick_k(t, Y, p, WINDOW, GAP, est=base)
        e = Local(t, Y, k=k, theiler=GAP, weight='gauss', fit='quad', deriv='both', window=WINDOW, settle='hover')
        r = e.iterate(p); q = r[0] if r is not None else p
        out.append((q, v, np.linalg.eigvals(e.fit_affine(q)[0])))
    return out


def sign_type(e): return tuple(sorted(np.sign(np.real(e)).astype(int)))


def job(a):
    name, z = a; out = []
    try:
        ds = observe(name, noise=z, samples_per_period=100, n_periods=300, seed=3)
        y = ds.Y[:, 0]; lag = max(1, round(tau0(y) * LAG_FRAC)); rng = np.random.default_rng(7)
        Y, C = detect(y, ds.dt, lag); K = refine(Y, ds.dt, C); sd = Y.std(0)
        # surrogate check: the strongest candidate's votes in each surrogate
        top = []
        for _ in range(N_SURR):
            _, Cs = detect(iaaft(y, rng), ds.dt, lag); top.append(max([c[1] for c in Cs], default=0))
        top = np.array(top)
        # split-half check
        h = len(y) // 2; halves = []
        for part in (y[:h], y[h:]):
            Yh, Ch = detect(part, ds.dt, lag); halves.append(refine(Yh, ds.dt, Ch))
        def surr_ok(v): return int((v > top).sum()) >= NEED
        def half_ok(q, e):
            return all(any(np.linalg.norm((qh - q) / sd) < AGREE and sign_type(eh) == sign_type(e) for qh, _, eh in H) for H in halves)
        flags = [(surr_ok(v), half_ok(q, e)) for q, v, e in K]
        truth = [(np.full(M, p['y'][0]), np.array(p['eig'], complex)) for p in ds.fixed_points]
        # which candidates are true (owned by a true point) vs false
        P = np.array([q for q, _, _ in K]).reshape(-1, M); T = np.array([t[0] for t in truth])
        Dm = np.linalg.norm((P[:, None] - T[None]) / sd, axis=2) if len(P) else np.zeros((0, len(T)))
        owner = np.where(Dm.min(1) < .5, Dm.argmin(1), -1) if len(P) else np.zeros(0, int)
        for j in range(len(T)):
            if (name, j) not in FAIR: continue
            mine = [i for i in range(len(K)) if owner[i] == j]
            out.append(dict(system=name, noise=z, kind='true', point=j, found=bool(mine),
                            surr=any(flags[i][0] for i in mine), half=any(flags[i][1] for i in mine),
                            both=any(flags[i][0] and flags[i][1] for i in mine), surr_top_max=int(top.max())))
        for i in range(len(K)):
            if owner[i] == -1:
                out.append(dict(system=name, noise=z, kind='false', point=-1, found=True, surr=flags[i][0], half=flags[i][1],
                                both=flags[i][0] and flags[i][1], surr_top_max=int(top.max())))
        out.append(dict(system=name, noise=z, kind='record', point=-1, found=len(K) > 0, surr=False, half=False, both=False,
                        surr_top_max=int(top.max())))
    except Exception as ex: print(name, z, 'FAILED', ex, flush=True)
    return out


def summary():
    d = pd.read_csv(OUT); lines = []
    for z, g in d.groupby('noise'):
        tr = g[(g.kind == 'true')]; f = g[g.kind == 'false']; n_rec = (g.kind == 'record').sum()
        fnd = tr[tr.found]
        lines.append(f'noise {z:.0%}: {n_rec} records, {len(tr)} true points, {fnd.shape[0]} found')
        for col, lab in (('surr', 'surrogate check'), ('half', 'split-half check'), ('both', 'BOTH (the rule)')):
            lines.append(f'   {lab:17s} keeps {fnd[col].mean() if len(fnd) else 0:4.0%} of found true points;'
                         f' false candidates kept per record {f[col].sum() / max(n_rec, 1):.2f} (of {len(f) / max(n_rec, 1):.2f})')
    txt = '\n'.join(lines); open(OUT.replace('.csv', '.txt'), 'w').write(txt + '\n'); print(txt)


if __name__ == '__main__':
    if '--summary' in sys.argv: summary(); sys.exit()
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', os.cpu_count()))) as ex:
        d = pd.DataFrame(sum(ex.map(job, list(itertools.product(NAMES, (0., .01, .03)))), []))
    d.to_csv(OUT, index=False); summary()
