"""Extension of so_ikeda.py: same Ikeda records, So's transform against a straight-line and a quadratic local fit (LQN for maps).
Every method picks ONE fixed point without knowing the truth: So by its tallest peak over the surrogate mean, the local fits by
the fixed point most starts agree on. k is NOT tuned; all values are shown."""
import sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from so_ikeda import ikeda, truth, trial
NOISE = (0., .01, .05, .15, .3); KS = (20, 40, 80, 160)

def local(x, k, quad, rng, starts=60):
    X = np.stack([x[1:-1], x[:-2]], 1); y = x[2:]; sd = x.std(); lo, hi = x.min(), x.max(); ends = []
    for c in rng.choice(x, starts):
        for it in range(40):
            d = np.abs(X - c).max(1); i = np.argpartition(d, k)[:k]; w = np.sqrt(np.clip(1 - (d[i] / d[i].max()) ** 2, 0, None)); D = X[i] - c
            F = [np.ones(k), D[:, 0], D[:, 1]] + ([D[:, 0] ** 2, D[:, 0] * D[:, 1], D[:, 1] ** 2] if quad else [])
            b = np.linalg.lstsq(np.stack(F, 1) * w[:, None], y[i] * w, rcond=None)[0]
            g = b[1] + b[2] - 1; s = (c - b[0]) / g if abs(g) > 1e-9 else np.inf       # f(c,c) + g*s = c: Newton step on the diagonal
            if not np.isfinite(s): break
            s = np.clip(s, -.5 * sd, .5 * sd); c = c + s
            if not lo <= c <= hi: break
            if abs(s) < 1e-5 * sd: ends.append((c, *np.sort_complex(np.linalg.eigvals([[b[1], b[2]], [1, 0]])))); break
    if not ends: return np.nan, np.full(2, np.nan), 0
    E = np.array(ends); L = E[:, 0].real; v = (np.abs(L[:, None] - L) < .05 * sd).sum(1); m = np.abs(L - L[v.argmax()]) < .05 * sd
    return np.median(L[m]), np.median(E[m, 1:].real, 0), m.sum() / starts

def job(a):
    eps, seed = a; rng = np.random.default_rng(seed); x0 = ikeda(1024, rng); x = x0 + eps * np.ptp(x0) / 2 * rng.uniform(-1, 1, 1024)
    out = {('line' if not q else 'quadratic', k): local(x, k, q, rng) for q in (False, True) for k in KS}
    r = trial((eps, seed, 300)); out[('So', 0)] = (r[1], r[5], r[4]); return eps, out

if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40; xs, ev, _ = truth(); rad = np.ptp(ikeda(20000, np.random.default_rng(0))) / 2
    with ProcessPoolExecutor(14) as ex: res = list(ex.map(job, [(e, 1000 + s) for e in NOISE for s in range(n)]))
    print(f'{n} records of 1024 points. true x* {xs:.4f}, eigenvalues {ev.round(3)}. "found" = within 5 % of the attractor radius.')
    for e in NOISE:
        print(f'\nnoise {e:.0%} of radius      found   location error (% of radius)   error of unstable eigenvalue (median, when found)')
        for key in res[0][1]:
            q = [r[1][key] for r in res if r[0] == e]; L = np.array([v[0] for v in q]); err = np.abs(L - xs) / rad; hit = err < .05
            E = np.array([v[1] for v in q])[hit]
            print(f'  {key[0]:9s} {("k=%d" % key[1]) if key[1] else "":6s}      {hit.mean():5.0%}   {100 * np.median(err[hit]) if hit.any() else np.nan:8.2f}                  {100 * np.nanmedian(np.abs(E[:, 0] - ev[0]) / abs(ev[0])) if hit.any() else np.nan:8.0f} %')
