"""SINDy (Brunton, Proctor & Kutz 2016, PNAS 113, 3932): sparse regression of the full-state velocity on a library of
candidate terms, here polynomials, fitted by sequentially thresholded least squares (pysindy's STLSQ). The fitted
model is a global ODE  dY/dt = Theta(Y) Xi, so its fixed points and Jacobian follow from the fitted equations: Newton
from many data points (as RKNet does), Jacobian by central differences of the fitted right-hand side.

Coordinates are standardized before fitting (so one threshold means the same in every system) and mapped back;
eigenvalues are unaffected by the scaling. Derivatives: the same sliding cubic as LQN (local.derivative 'both').

Options (development-system grid in bench/sindy_tune.py). FROZEN (Marty, 2026-12-28): degree 3, threshold 0.01, alpha 0.05:
  degree    : polynomial library degree (2 or 3)
  threshold : STLSQ threshold in standardized units
  alpha     : ridge penalty inside STLSQ
Returns candidates in the scoring format: (location, votes, eigenvalues)."""
import numpy as np
from .local import derivative


class SINDy:
    def __init__(self, t, Y, degree=3, threshold=0.01, alpha=0.05, window=5):   # frozen 2026-12-28
        import pysindy as ps
        Y = np.asarray(Y, float); self.mu, self.sd = Y.mean(0), Y.std(0)
        Z, dZ, _ = derivative(t, (Y - self.mu) / self.sd, order='both', window=window)
        self.Z = Z
        self.model = ps.SINDy(feature_library=ps.PolynomialLibrary(degree=degree),
                              optimizer=ps.STLSQ(threshold=threshold, alpha=alpha))
        self.model.fit(Z, t=float(np.median(np.diff(t))), x_dot=dZ)

    def f(self, z):
        return self.model.predict(np.atleast_2d(z))[0]

    def jac(self, z, h=1e-6):
        J = np.empty((len(z), len(z)))
        for j in range(len(z)):
            e = np.zeros(len(z)); e[j] = h; J[:, j] = (self.f(z + e) - self.f(z - e)) / (2 * h)
        return J

    def _newton(self, z, iters=60, tol=1e-10):
        lo, hi = self.Z.min(0), self.Z.max(0); rng = hi - lo
        for _ in range(iters):
            try: step = np.linalg.solve(self.jac(z), -self.f(z))
            except np.linalg.LinAlgError: return None
            n = np.linalg.norm(step); step *= min(1., .5 / max(n, 1e-12)); z = z + step
            if not np.isfinite(z).all(): return None
            if n < tol: break
        if np.any(z < lo - .5 * rng) or np.any(z > hi + .5 * rng): return None
        return z if np.linalg.norm(self.f(z)) < 1e-6 else None

    def candidates(self, n_starts=40, seed=0, radius=.2, min_votes=3):
        """Fixed points reached by Newton from n_starts data points, merged within radius (standardized units);
        those reached from at least min_votes starts, with the eigenvalues of the fitted Jacobian there."""
        rs = np.random.default_rng(seed); C = []
        for i in rs.choice(len(self.Z), n_starts, replace=False):
            z = self._newton(self.Z[i].copy())
            if z is None: continue
            for c in C:
                if np.linalg.norm(c[0] / c[1] - z) < radius: c[0] += z; c[1] += 1; break
            else: C.append([z.copy(), 1])
        out = []
        for s, v in sorted(C, key=lambda c: -c[1]):
            if v < min_votes: continue
            z = s / v; zz = self._newton(z.copy()); z = z if zz is None else zz
            out.append((self.mu + self.sd * z, v, np.linalg.eigvals(self.jac(z))))
        return out
