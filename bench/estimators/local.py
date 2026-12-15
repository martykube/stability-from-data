"""Phase 2 local estimators (proposal RQ1). All share one loop, the affine fixed-point iteration:
    pick a neighbourhood of the guess c -> fit  dY/dt ~ A Y + b  -> c <- -A^-1 b  -> repeat,
and differ in how they choose and weight the neighbourhood and how they fit.

Options:
  theiler  : keep at most one neighbour per pass, i.e. neighbours must be > theiler samples apart in time
             (the naive k-NN takes a whole segment of a single pass at fine sampling)
  fit      : 'ols' (least squares) or 'tls' (total least squares: noise in Y as well as in dY/dt)
  weight   : 'knn' (k nearest, equal weights) or 'gauss' (S-map-like kernel, bandwidth = k-th distance / 2)
  deriv    : 2 or 4 (order of the central-difference derivative)
Delay embedding of a scalar series: embed(y, m, lag) -> vectors (y_t, y_{t-lag}, ...), whose fixed point is
(y*, y*, ...); the flow eigenvalues are invariant, so the same estimator applies.
find_all() runs the iteration from many starts and returns the distinct fixed points it converges to.
"""
import numpy as np
from scipy.spatial import cKDTree


def derivative(t, Y, order=2, spp=None):
    h = np.median(np.diff(t))
    if order == 'sg':                                  # Savitzky-Golay: cubic fit over ~1/8 period
        from scipy.signal import savgol_filter
        w = max(7, (spp or 50) // 8) | 1
        return Y, savgol_filter(Y, w, 3, deriv=1, delta=h, axis=0), h
    if order == 4:
        d = (-Y[4:] + 8 * Y[3:-1] - 8 * Y[1:-3] + Y[:-4]) / (12 * h)
        return Y[2:-2], d, h
    return Y[1:-1], (Y[2:] - Y[:-2]) / (2 * h), h


def embed(y, m, lag):
    y = np.asarray(y).ravel()
    n = len(y) - (m - 1) * lag
    return np.column_stack([y[(m - 1 - j) * lag:(m - 1 - j) * lag + n] for j in range(m)])


class Local:
    def __init__(self, t, Y, k=60, theiler=None, fit='ols', weight='knn', deriv=2, spp=None):
        self.P, self.D, self.h = derivative(t, np.asarray(Y, float), deriv, spp)
        self.s = self.P.std(0)
        self.Z = self.P / self.s
        self.tree = cKDTree(self.Z)
        self.k, self.fit, self.weight = k, fit, weight
        self.theiler = theiler if theiler is not None else (max(1, spp // 4) if spp else 0)
        self.drate = np.abs(self.D).std(0) / np.abs(self.P).std(0)     # typical rate, for TLS scaling

    def neighbours(self, c):
        z = c / self.s
        if not self.theiler:
            d, i = self.tree.query(z, self.k)
            return d, i
        d, i = self.tree.query(z, min(len(self.Z), self.k * 40))
        keep, taken = [], []
        for dd, ii in zip(d, i):                      # one representative per pass
            if all(abs(ii - j) > self.theiler for j in taken):
                keep.append((dd, ii)); taken.append(ii)
                if len(keep) == self.k: break
        keep = np.array(keep)
        return keep[:, 0], keep[:, 1].astype(int)

    def fit_affine(self, c):
        d, i = self.neighbours(c)
        X, Dd = self.P[i], self.D[i]
        w = np.ones(len(i)) if self.weight == 'knn' else np.exp(-(d / (0.5 * d.max() + 1e-12)) ** 2)
        sw = np.sqrt(w)[:, None]
        if self.fit == 'quad':
            Xc = X - c
            n = X.shape[1]; iu = np.triu_indices(n)
            Q = np.einsum('ki,kj->kij', Xc / self.s, Xc / self.s)[:, iu[0], iu[1]]
            M = np.c_[np.ones(len(i)), Xc, Q] * sw
            coef, *_ = np.linalg.lstsq(M, Dd * sw, rcond=None)
            A = coef[1:n + 1].T
            return A, coef[0] - A @ c
        if self.fit == 'ols':
            M = np.c_[X, np.ones(len(i))] * sw
            coef, *_ = np.linalg.lstsq(M, Dd * sw, rcond=None)
            return coef[:-1].T, coef[-1]
        # TLS: centre (weighted), scale derivative columns so both blocks have comparable noise, SVD
        mx = (w[:, None] * X).sum(0) / w.sum(); md = (w[:, None] * Dd).sum(0) / w.sum()
        sc = 1.0 / self.drate
        Zm = np.c_[(X - mx) / self.s, (Dd - md) * sc / self.s] * sw
        _, _, Vt = np.linalg.svd(Zm, full_matrices=False)
        V = Vt.T; n = X.shape[1]
        V12, V22 = V[:n, n:], V[n:, n:]
        B = -V12 @ np.linalg.inv(V22)                 # (D sc / s) ~ (X / s) B
        # D_s = diag(sc/s) A diag(s) X_s  and  D_s ~ X_s B  =>  A = diag(s/sc) B^T diag(1/s)
        A = np.diag(self.s / sc) @ B.T @ np.diag(1.0 / self.s)
        b = md - A @ mx
        return A, b

    def iterate(self, c0, iters=30, tol=1e-6):
        c = np.asarray(c0, float)
        for _ in range(iters):
            A, b = self.fit_affine(c)
            try: cn = np.linalg.solve(A, -b)
            except np.linalg.LinAlgError: return None
            if not np.all(np.isfinite(cn)): return None
            if np.linalg.norm((cn - c) / self.s) < tol: c = cn; break
            c = cn
        else:
            if np.linalg.norm((cn - c) / self.s) > 1e-3: return None
        # must land inside the data: a fixed point the data never visits isn't estimable
        if self.tree.query(c / self.s)[0] > 1.0: return None
        return c, np.linalg.eigvals(A)

    def find_all(self, n_starts=40, seed=0, merge=0.05):
        """Distinct fixed points reached from n_starts random data points: list of (x, eigenvalues, support),
        support = number of starts that converged there (a cheap plausibility score for rejecting spurious ones)."""
        rng = np.random.default_rng(seed)
        out = []
        for j in rng.choice(len(self.P), n_starts, replace=False):
            r = self.iterate(self.P[j])
            if r is None: continue
            for q in out:
                if np.linalg.norm((r[0] - q[0]) / self.s) < merge: q[2] += 1; break
            else:
                out.append([r[0], r[1], 1])
        return [tuple(q) for q in out]


class LocalMap(Local):
    """Derivative-free variant (local DMD): fit the time-tau map  Y(t+tau) ~ M Y(t) + b  on the neighbourhood,
    fixed point c = (I - M)^-1 b, flow eigenvalues = log(eig M) / tau. Avoids the 1/h noise amplification
    of finite differences at fine sampling."""
    def __init__(self, t, Y, tau_steps, k=60, theiler=None, weight='knn', spp=None):
        Y = np.asarray(Y, float)
        self.h = np.median(np.diff(t)); self.tau = tau_steps * self.h
        self.P, self.Q = Y[:-tau_steps], Y[tau_steps:]
        self.s = self.P.std(0); self.Z = self.P / self.s; self.tree = cKDTree(self.Z)
        self.k, self.weight, self.fit = k, weight, 'map'
        self.theiler = theiler if theiler is not None else (max(1, spp // 4) if spp else 0)

    def fit_affine(self, c):
        d, i = self.neighbours(c)
        w = np.ones(len(i)) if self.weight == 'knn' else np.exp(-(d / (0.5 * d.max() + 1e-12)) ** 2)
        sw = np.sqrt(w)[:, None]
        M_, *_ = np.linalg.lstsq(np.c_[self.P[i], np.ones(len(i))] * sw, self.Q[i] * sw, rcond=None)
        M, b = M_[:-1].T, M_[-1]
        n = len(b)
        # express as an affine flow  A (x - c):  A = logm(M)/tau via eigen-decomposition; fixed point of the map
        return M, b

    def iterate(self, c0, iters=30, tol=1e-6):
        c = np.asarray(c0, float); n = len(c)
        for _ in range(iters):
            M, b = self.fit_affine(c)
            try: cn = np.linalg.solve(np.eye(n) - M, b)
            except np.linalg.LinAlgError: return None
            if not np.all(np.isfinite(cn)): return None
            if np.linalg.norm((cn - c) / self.s) < tol: c = cn; break
            c = cn
        else:
            if np.linalg.norm((cn - c) / self.s) > 1e-3: return None
        if self.tree.query(c / self.s)[0] > 1.0: return None
        mu = np.linalg.eigvals(M).astype(complex)
        return c, np.log(mu) / self.tau
