"""Why is the eigenvalue ~20 % off with no noise? Local fits AT the true point; full state (u,v) vs 2 or 3 delays; growing record."""
import numpy as np
from so_ikeda import step, truth
from scipy.optimize import fsolve
xs, ev, _ = truth(); P = fsolve(lambda p: np.array(step(*p)) - p, (.53, .25), xtol=1e-13)
def rec(n, rng):
    u, v = rng.uniform(0, .5, 2); o = np.empty((n, 2))
    for i in range(n + 500):
        u, v = step(u, v)
        if i >= 500: o[i - 500] = u, v
    return o
def fit(X, Y, c, k):
    d = np.abs(X - c).max(1); i = np.argpartition(d, k)[:k]; D = X[i] - c; m = D.shape[1]
    F = np.column_stack([np.ones(k), D] + [D[:, a] * D[:, b] for a in range(m) for b in range(a, m)])
    B, *_ = np.linalg.lstsq(F, Y[i], rcond=None); return B[1:1 + m].T, np.sqrt(np.mean((Y[i] - F @ B) ** 2)), d[i].max()
for n in (1024, 10000, 200000):
    R = {'state': [], '2 delays': [], '3 delays': []}
    for s in range(12 if n < 1e5 else 3):
        Z = rec(n, np.random.default_rng(s)); x = Z[:, 0]; k = 40
        J, r, d = fit(Z[:-1], Z[1:], P, k); R['state'].append((np.linalg.eigvals(J).real.min(), r, d))
        for m in (2, 3):
            X = np.stack([x[m - 1 - j:-1 - j] for j in range(m)], 1); a, r, d = fit(X, x[m:, None], np.full(m, xs), k)
            C = np.vstack([a, np.eye(m)[:-1]]); R[f'{m} delays'].append((np.linalg.eigvals(C).real.min(), r, d))
    for q, v in R.items():
        v = np.array(v); print(f'n {n:6d} {q:9s} k=40: unstable eigenvalue median {np.median(v[:,0]):6.3f} (true {ev[0]:.3f}) spread {v[:,0].min():.2f}..{v[:,0].max():.2f}  residual {np.median(v[:,1]):.4f}  radius {np.median(v[:,2]):.3f}')
