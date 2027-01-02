"""Where should I look? Time series in -> ranked candidate fixed points + local stability where the data support it.
  scan.py data.csv [--dt 0.01] [--scalar COL --m 3 --lag L] [--json out.json] [--force]
CSV: one row per sample; a column named t is used as time. Deliberately leans to FALSE POSITIVES: every candidate is
listed, graded A (likely), B (plausible), C (long shot). Eigenvalues carry a 90% bootstrap range and a separate grade,
because location survives noise much better than rates do."""
import os, sys, argparse, json, warnings
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.signal import savgol_filter, periodogram
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); warnings.filterwarnings('ignore')
from estimators.local import Local, embed
from predictor import quad

def period_samples(Y):
    """dominant period in samples, from the coordinate with the sharpest spectral peak"""
    best = (0, 50)
    for y in ((Y - Y.mean(0)) / Y.std(0)).T:
        f, p = periodogram(y); p = np.convolve(p, np.ones(5) / 5, 'same'); p[f < 4 / len(y)] = 0; j = p.argmax(); best = max(best, (p[j] / p.sum(), 1 / max(f[j], 1e-9)))
    return float(np.clip(best[1], 8, len(Y) / 10))

# "not our case": thresholds set on development records by bench/not_our_case.py (2026-12-18)
STEADY_NOISE, TREND_R2, PERIODIC_BROADBAND = .5, .65, .003

def record_check(Y, period, noise):
    """Is this record our case (aperiodic, recurrent, not dominated by noise)? Returns (label, measures).
    steady: noise is half the spread or more. trending: a straight line in time explains most of the variance of a
    coordinate or more (0.65; margin is narrow: Arneodo over 100 turns scores 0.53, the made-up trends 0.74+). periodic: almost all the power sits in narrow lines at multiples of the dominant frequency
    (broadband share below PERIODIC_BROADBAND, median over coordinates); chaos always has a broadband part between
    the lines, white noise adds only about noise**2 of it. The scan stops there (out of scope, see notes/history/scope-and-schedule.md)."""
    Z = (Y - Y.mean(0)) / Y.std(0); n = len(Z); t = np.arange(n) - (n - 1) / 2
    r2 = float(max(np.corrcoef(t, z)[0, 1] ** 2 for z in Z.T))
    w = np.hanning(n); bb = []
    for z in Z.T:
        p = np.abs(np.fft.rfft(z * w)) ** 2; p[0] = 0; f = np.arange(len(p))
        f0 = n / period; lines = np.zeros(len(p), bool)
        for h in range(1, int(len(p) / max(f0, 1))):
            c = h * f0; lines |= np.abs(f - c) <= max(3, .02 * c)      # 3 bins, or 2% of the line's frequency
        bb.append(p[~lines].sum() / p.sum())
    broad = float(np.median(bb))
    m = dict(noise=noise, trend_r2=r2, broadband=broad)
    if noise >= STEADY_NOISE: return 'steady or noise', m
    if r2 >= TREND_R2: return 'trending', m
    if broad < PERIODIC_BROADBAND: return 'periodic', m
    return 'ours', m

def match(a, b):
    C = np.abs(a[:, None] - b[None])**2; i, j = linear_sum_assignment(C); return b[j][np.argsort(i)]

def kind(e):
    u = int((e.real > 0).sum()); c = bool((abs(e.imag) > 1e-9 * abs(e).max()).any())
    return ('saddle-focus' if c else 'saddle') if 0 < u < len(e) else ('unstable ' if u else 'stable ') + ('focus' if c else 'node')

def returns(est, c):
    """passes near c: how often, how close, how long. Radius 0.5 std, or 1.5x the closest approach if the data stays further out"""
    d = np.linalg.norm((est.P - c) / est.s, axis=1); r = float(max(.5, 1.5 * d.min())); ins = d < r; e = np.flatnonzero(np.diff(np.r_[0, ins.astype(int), 0])); a, b = e[::2], e[1::2]
    m = np.array([d[i:j].min() for i, j in zip(a, b)]); return dict(radius=r, visits=len(m), closest=float(d.min()), median_closest=float(np.median(m)) if len(m) else None, median_stay=float(np.median(b - a) * est.h) if len(m) else None)

def vote(landings, s, radius):
    """Landings -> [(mean point, votes)]: repeatedly take the landing with the most others within radius (std), and pool them."""
    P = np.array(landings, float).reshape(-1, len(s)) / s; out = []
    while len(P):
        n = np.array([(np.linalg.norm(P - p, axis=1) < radius) for p in P]); g = n[n.sum(1).argmax()]
        out.append((P[g].mean(0) * s, int(g.sum()))); P = P[~g]
    return out

def find_candidates(Y, dt, window, k, gap, n_starts=60, seed=0, radius=.2, settle='strict', eig=False):
    """The patch detector on its own: raw record in, places to look out, most votes first. See notebooks/patch_detector.ipynb."""
    est = Local(np.arange(len(Y)) * dt, Y, k=k, theiler=gap, weight='gauss', fit='quad', deriv='both', window=window, settle=settle)
    picks = np.random.default_rng(seed).choice(len(est.P), n_starts, replace=False)
    r = [est.iterate(est.P[i]) for i in picks]
    C = vote([q[0] for q in r if q is not None], est.s, radius)
    return [(p, v, np.linalg.eigvals(est.fit_affine(p)[0])) for p, v in C] if eig else C

def scan(Y, dt, diagonal=False, n_starts=80, k=120, merge=.2, seed=0, force=False):
    Y = np.asarray(Y, float); sd = Y.std(0); T = period_samples(Y)
    noise = float(np.median(np.abs(np.diff(Y, 3, axis=0)) / np.sqrt(20) / sd) / .6745)
    case, measures = record_check(Y, T, noise)
    if case != 'ours' and not force: return dict(n=len(Y), noise=noise, period=T * dt, case=case, case_measures=measures, candidates=[])
    spp = int(round(T)); est = Local(np.arange(len(Y)) * dt, Y, k=min(k, max(30, len(Y) // 20)), weight='gauss', fit='quad', deriv='sg', spp=spp)
    if noise < 1e-3: est.D = savgol_filter(Y, 5, 3, deriv=1, delta=dt, axis=0)
    win = 5 if noise < 1e-3 else max(7, spp // 8) | 1; rng = np.random.default_rng(seed); hits = []
    for c, ev, n in est.find_all(n_starts, seed=seed, merge=.02):
        if diagonal and np.ptp(c) / sd.mean() > .3: continue
        hits.append([c, n])
    hits.sort(key=lambda q: -q[1]); C = []
    for c, n in hits:                                          # pool nearby answers: noise splits one point into many
        for q in C:
            if np.linalg.norm((c - q['c']) / sd) < merge: q['w'].append((c, n)); break
        else: C.append(dict(c=c, w=[(c, n)]))
    out = []
    for q in C:
        n = sum(w for _, w in q['w']); c = sum(w * x for x, w in q['w']) / n; d, i = est.neighbours(c); w = np.exp(-(d / (.5 * d.max() + 1e-12)) ** 2)
        e0 = np.linalg.eigvals(quad(est.P[i], est.D[i], c, sd, w)[0]).astype(complex); e0 = e0[np.argsort(-e0.real)]; B = []; K = []
        for _ in range(60):
            j = rng.integers(0, len(i), len(i))
            try: b = np.linalg.eigvals(quad(est.P[i][j], est.D[i][j], c, sd, w[j])[0]).astype(complex); B.append(match(e0, b)); K.append(kind(b))
            except np.linalg.LinAlgError: pass
        B = np.array(B); spread = float(np.median(np.max(np.abs(B - e0) / (abs(e0) + 1e-12), axis=1))); kd = kind(e0); agree = K.count(kd) / len(K)
        r = dict(x=c.tolist(), support=n, starts=n_starts, grade='A' if n >= .075 * n_starts else 'B' if n >= 2 else 'C', kind=kd, kind_agreement=round(agree, 2), eig=[[v.real, v.imag] for v in e0],
                 re_lo=np.percentile(B.real, 5, axis=0).tolist(), re_hi=np.percentile(B.real, 95, axis=0).tolist(), eig_spread=spread,
                 rates='good' if spread < .1 else 'rough' if spread < .4 else 'not reliable', window_warning=bool(abs(e0).max() * dt * win > 2), **returns(est, c))
        if kd == 'saddle-focus' and len(e0) == 3:
            cp = e0[abs(e0.imag) > 1e-9][0]; lr = e0[abs(e0.imag) <= 1e-9][0].real; r['nu'] = abs(cp.real / lr)
            if cp.real > 0: r['growth_per_turn'] = float(np.exp(min(50, 2 * np.pi * cp.real / abs(cp.imag))))
        out.append(r)
    out.sort(key=lambda r: (r['grade'], -r['support'])); return dict(n=len(Y), noise=noise, period=T * dt, case=case, case_measures=measures, candidates=out)

def show(R):
    print(f"{R['n']} samples, noise about {R['noise'] * 100:.2g}% of spread, dominant period {R['period']:.4g}")
    if R['case'] != 'ours':
        print(f"NOT OUR CASE: the record looks {R['case']} ({', '.join(f'{k} {v:.3g}' for k, v in R['case_measures'].items())}); "
              "the method assumes an aperiodic record that keeps coming back near its fixed points" + ("; scanned anyway (--force), treat every candidate as a long shot." if R['candidates'] else ", so it does not scan this one (--force scans it anyway)."))
    print(f"{len(R['candidates'])} places to look:")
    for j, r in enumerate(R['candidates'], 1):
        print(f"\n{j}. [{r['grade']}] ({', '.join(f'{v:.4g}' for v in r['x'])})  reached from {r['support']}/{r['starts']} starts\n   looks like: {r['kind']} ({r['kind_agreement']:.0%} of refits agree); rates {r['rates']}" + ('; fast rate may be biased by smoothing' if r['window_warning'] else ''))
        print('   eigenvalues: ' + '; '.join(f"{a:.3g}{f'{b:+.3g}i' if abs(b) > 1e-9 else ''} [Re {l:.3g} to {h:.3g}]" for (a, b), l, h in zip(r['eig'], r['re_lo'], r['re_hi'])))
        print(f"   trajectory: {r['visits']} passes within {r['radius']:.2g} std, closest {r['closest']:.2g} std" + (f"; nu = {r['nu']:.2g}" if 'nu' in r else '') + (f"; grows x{r['growth_per_turn']:.3g} per turn" if 'growth_per_turn' in r else ''))

if __name__ == '__main__':
    import pandas as pd
    a = argparse.ArgumentParser(); a.add_argument('csv'); a.add_argument('--dt', type=float); a.add_argument('--scalar'); a.add_argument('--m', type=int, default=3); a.add_argument('--lag', type=int); a.add_argument('--json')
    a.add_argument('--force', action='store_true', help='scan even a record that looks periodic, steady or trending'); a = a.parse_args()
    D = pd.read_csv(a.csv); dt = a.dt or (float(np.median(np.diff(D.t))) if 't' in D else 1.); V = D.drop(columns=['t'], errors='ignore')
    if a.scalar: y = V[a.scalar].values; Y = embed(y, a.m, a.lag or max(1, round(period_samples(y[:, None]) / 8)))
    else: Y = V.values
    R = scan(Y, dt, diagonal=bool(a.scalar), force=a.force); show(R)
    if a.json: json.dump(R, open(a.json, 'w'), indent=1)
