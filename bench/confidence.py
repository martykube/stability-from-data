"""Confidence per eigenvalue for LQN. Walk-through: notebooks/confidence.ipynb; calibration: calibrate_confidence.py.

Two parts, because resampling cannot see bias:
  scatter : refit the local quadratic on the same neighbours drawn with replacement. Neighbours are one per pass
            (theiler = gap), so this resamples whole VISITS, not samples. Radius = 90th percentile of |e_boot - e|.
  hood    : refit at the same point with fewer neighbours (k 240 and 360, main window). The quadratic only roughly
            describes the flow across a big neighbourhood, and that error moves neither with resampling nor with
            the window; it is the likely cause of the clean-data gap. Radius = largest |e_k - e|. Part of `radius`.
  bias    : refit at the same point with narrower smoothing windows. Smoothing bias grows steeply with the window,
            so the move from the narrower windows shows roughly how far the main window has been pulled.
            Radius = largest |e_w - e| over the other windows.
Settings match scan.find_candidates: k nearest, one per pass, Gaussian weights, quadratic, position and velocity
from the same sliding cubic.
Reported radius = WIDEN * (scatter + bias + hood). With fixed k 480 and WIDEN = 1 this covered the truth 83% / 94% / 90%
at noise 0 / 1 / 3% (results/confidence-calibration.txt). With the frozen k rule (krule.py; neighbourhood checks at k/2 and
3k/4) the estimates are better and the radius about 3x tighter under noise, but WIDEN = 1 covers only 79% / 82% / 86%
(results/confidence-calibration-krule.txt). One factor for all noise levels, fitted on the development systems, restores
nominal 90%: 1.46 (91% / 89% / 89%). Frozen 2026-12-21 at WIDEN = 1.5. Use it together with the k rule."""
import numpy as np
from estimators.local import Local
from scoring import pair

WIDEN = 1.5


def quad_slope(est, c, idx, w):
    """The slope matrix of Local.fit_affine (fit='quad'), on a given set of neighbours and weights."""
    X, D = est.P[idx], est.D[idx]; Xc = X - c; n = X.shape[1]; iu = np.triu_indices(n); sw = np.sqrt(w)[:, None]
    Q = np.einsum('ki,kj->kij', Xc / est.s, Xc / est.s)[:, iu[0], iu[1]]
    coef = np.linalg.lstsq(np.c_[np.ones(len(idx)), Xc, Q] * sw, D * sw, rcond=None)[0]
    return coef[1:n + 1].T


def model(t, Y, window, k=480, gap=25):
    return Local(t, Y, k=k, theiler=gap, weight='gauss', fit='quad', deriv='both', window=window)


def confidence(t, Y, c, window=13, others=(7, 9), k=480, gap=25, n_boot=100, seed=0, hoods=(240, 360)):
    """Eigenvalues at c, and per eigenvalue: scatter radius, bias radius, the neighbourhood radius,
    the 90% radius, and the eigenvalues from each other window and neighbourhood size."""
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
    Kd = {}
    for kk in hoods:
        o = model(t, Y, window, kk, gap); Kd[kk] = pair(e, np.linalg.eigvals(o.fit_affine(c)[0]))
    hood = np.max([abs(v - e) for v in Kd.values()], axis=0) if Kd else np.zeros(len(e))
    return dict(eig=e, scatter=scatter, bias=bias, hood=hood, radius=WIDEN * (scatter + bias + hood), windows=W, hoods=Kd)
