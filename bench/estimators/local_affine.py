"""Baseline local estimator (proposal RQ1): affine fixed-point iteration on full-state data.
Fit dY/dt ~ A Y + b on the k points nearest the current guess (derivatives by central differences),
set the guess to the fixed point of the fit, -A^-1 b, and repeat. Returns the fixed point and eig(A)."""
import numpy as np
from scipy.spatial import cKDTree


def estimate(t, Y, x0=None, k=400, iters=20):
    dt = np.diff(t)
    dY = (Y[2:] - Y[:-2]) / (t[2:] - t[:-2])[:, None]
    P = Y[1:-1]
    s = P.std(0); Z = P / s
    tree = cKDTree(Z)
    x = (P.mean(0) if x0 is None else np.asarray(x0, float)) / s
    for _ in range(iters):
        _, idx = tree.query(x, k)
        Xl = np.c_[P[idx], np.ones(len(idx))]
        coef, *_ = np.linalg.lstsq(Xl, dY[idx], rcond=None)
        A, b = coef[:-1].T, coef[-1]
        xn = np.linalg.solve(A, -b) / s
        if np.linalg.norm(xn - x) < 1e-6: x = xn; break
        x = xn
    return x * s, np.linalg.eigvals(A)
