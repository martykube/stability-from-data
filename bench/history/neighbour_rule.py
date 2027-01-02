"""How the rule for picking neighbours changes LQN on Rossler. gap = least time between chosen points, in turns. Fit at the true point and full search."""
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from protocol import observe
from estimators.local import Local
X = np.array([.00703, -.03513, .03513]); EV = np.array([.0970 + .9952j, -5.687]); GAPS = (0, .05, .125, .25, .5, 1.)
def ends(e, c):
    for _ in range(25):
        A, b = e.fit_affine(c); n = np.linalg.solve(A, -b)
        if not np.all(np.abs(n / e.s) < 8): return None, A
        if np.linalg.norm((n - c) / e.s) < 1e-4: return n, A
        c = n
    return None, A
def job(a):
    noise, gap, k, seed = a; ds = observe('Rossler', noise=noise, samples_per_period=100, n_periods=300, seed=seed)
    e = Local(ds.t, ds.Y, k=k, theiler=int(gap * 100), weight='gauss', fit='quad', deriv='sg', spp=100); out = []
    d, i = e.neighbours(X); v = 1 + (np.diff(np.sort(i)) > 50).sum()
    for c in (X, np.array([3., -3., 1.])):
        n, A = ends(e, c) if c is not X else (X, e.fit_affine(X)[0]); w = np.linalg.eigvals(A).astype(complex); w = w[np.argsort(w.real)]
        out += [np.nan if n is None else np.linalg.norm((n - X) / e.s), abs(w[-1].real - .097), abs(abs(w[-1].imag) - .9952) / .9952, abs(w[0].real + 5.687) / 5.687]
    return noise, gap, k, v, d.max(), *out
if __name__ == '__main__':
    J = [(z, g, k, s) for z in (0., .01) for k in (120, 480) for g in GAPS for s in range(6)]
    with ProcessPoolExecutor(14) as ex: R = np.array(list(ex.map(job, J)), float)
    for z in (0., .01):
        for k in (120, 480):
            print(f'\nnoise {z:.0%}, {k} points    visits  reach(std) | fit at the true point: growth err, freq err, real err | search from (3,-3,1): settles, distance')
            for g in GAPS:
                q = R[(R[:, 0] == z) & (R[:, 1] == g) & (R[:, 2] == k)]; m = np.nanmedian(q, 0)
                print(f'  gap {g:5.3f} turn          {m[3]:5.0f}   {m[4]:6.2f}    |  {m[6]:.4f}   {m[7]:6.1%}   {m[8]:6.1%}      |  {np.isfinite(q[:, 9]).mean():4.0%}   {m[9]:.4f}')
