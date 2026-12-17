"""Confidence per eigenvalue for LQN. Walk-through: notebooks/confidence.ipynb; calibration: calibrate_confidence.py.

Two parts, because resampling cannot see bias:
  scatter : refit the local quadratic on the same neighbours drawn with replacement. Neighbours are one per pass
            (theiler = gap), so this resamples whole VISITS, not samples. Radius = 90th percentile of |e_boot - e|.
  bias    : refit at the same point with narrower smoothing windows. Smoothing bias grows steeply with the window,
            so the move from the narrower windows shows roughly how far the main window has been pulled.
            Radius = largest |e_w - e| over the other windows.
Settings match scan.find_candidates: k nearest, one per pass, Gaussian weights, quadratic, position and velocity
from the same sliding cubic.
Reported radius = WIDEN * (scatter + bias). On the development systems the plain sum covers the truth 85% (1% noise)
and 78% (3% noise) of the time, not 90%; WIDEN is the factor that brings noisy data to 90% (results/confidence-calibration.txt,
notebooks/confidence.ipynb section 5). Clean data needs more (3.7x): a bias the window change does not see."""
import numpy as np
from estimators.local import Local
from scoring import pair

WIDEN = 1.6


def quad_slope(est, c, idx, w):
    """The slope matrix of Local.fit_affine (fit='quad'), on a given set of neighbours and weights."""
    X, D = est.P[idx], est.D[idx]; Xc = X - c; n = X.shape[1]; iu = np.triu_indices(n); sw = np.sqrt(w)[:, None]
    Q = np.einsum('ki,kj->kij', Xc / est.s, Xc / est.s)[:, iu[0], iu[1]]
    coef = np.linalg.lstsq(np.c_[np.ones(len(idx)), Xc, Q] * sw, D * sw, rcond=None)[0]
    return coef[1:n + 1].T


def model(t, Y, window, k=480, gap=25):
    return Local(t, Y, k=k, theiler=gap, weight='gauss', fit='quad', deriv='both', window=window)


def confidence(t, Y, c, window=13, others=(7, 9), k=480, gap=25, n_boot=100, seed=0):
    """Eigenvalues at c, and per eigenvalue: scatter radius, bias radius, the 90% radius, and the eigenvalues from each other window."""
    est = model(t, Y, window, k, gap); d, i = est.neighbours(c); w = np.exp(-(d / (.5 * d.max() + 1e-12))**2)
    e = np.linalg.eigvals(quad_slope(est, c, i, w)).astype(complex); e = e[np.argsort(-e.real)]
    rng = np.random.default_rng(seed); B = []
    for _ in range(n_boot):
        j = rng.integers(0, len(i), len(i)); B.append(pair(e, np.linalg.eigvals(quad_slope(est, c, i[j], w[j]))))
    scatter = np.percentile(abs(np.array(B) - e), 90, axis=0)
    W = {}
    for win in others:
        o = model(t, Y, win, k, gap); W[win] = pair(e, np.linalg.eigvals(o.fit_affine(c)[0]))
    bias = np.max([abs(v - e) for v in W.values()], axis=0) if W else np.zeros(len(e))
    return dict(eig=e, scatter=scatter, bias=bias, radius=WIDEN * (scatter + bias), windows=W)
