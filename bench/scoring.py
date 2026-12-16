"""The one scorer for every method. Walk-through: notebooks/scoring.ipynb; cross-check: crosscheck_scoring.py.

A method hands in candidates: [(point, votes, eigenvalues)], most votes first. The truth is [(point, eigenvalues)].
Rules: a candidate belongs to the true point nearest to it, if that is within RADIUS std; otherwise it is FALSE. A true point is
FOUND if any candidate belongs to it; the nearest one is marked and the others are DUPLICATES. Eigenvalues are paired so the
sum of squared distances is smallest (plain distances can tie: for true 1, 2 and answers 3, 4 both pairings add up to 4). Growth rate = largest real part."""
import numpy as np
from scipy.optimize import linear_sum_assignment
RADIUS = 0.2


def pair(true, est):
    """Estimated eigenvalues reordered to match the true ones."""
    true, est = np.asarray(true, complex), np.asarray(est, complex)
    return est[linear_sum_assignment(abs(true[:, None] - est[None])**2)[1]]


def score_run(candidates, truth, s, radius=RADIUS):
    """One record. Returns (one dict per true point, counts of candidates)."""
    P = np.array([c[0] for c in candidates], float).reshape(-1, len(s)); T = np.array([t[0] for t in truth], float)
    D = np.linalg.norm((P[:, None] - T[None]) / s, axis=2)
    owner = np.where(D.min(1) < radius, D.argmin(1), -1) if len(P) else np.zeros(0, int); rows = []
    for j, (_, te) in enumerate(truth):
        r = dict(point=j, found=False, loc=np.nan, worst=np.nan, growth=np.nan, type_ok=False)
        if (owner == j).any():
            i = np.where(owner == j, D[:, j], np.inf).argmin(); te = np.asarray(te, complex); e = pair(te, candidates[i][2]); g = te.real.max()
            r.update(found=True, loc=D[i, j], worst=float((abs(e - te) / abs(te)).max()),
                     growth=float(abs(e.real.max() - g) / abs(g)), type_ok=bool((np.sign(e.real) == np.sign(te.real)).all()))
        rows.append(r)
    found = sum(r['found'] for r in rows)
    return rows, dict(candidates=len(P), real=found, duplicate=int((owner >= 0).sum()) - found, false=int((owner < 0).sum()))


def share(good, system, n=2000, seed=0):
    """Share of true points that are good, with a 90% range from resampling whole systems (points in one system are not independent)."""
    good, system = np.asarray(good, float), np.asarray(system); u = np.unique(system)
    a = np.array([good[system == q].sum() for q in u]); b = np.array([(system == q).sum() for q in u])
    i = np.random.default_rng(seed).integers(len(u), size=(n, len(u)))
    return (good.mean(), *np.percentile(a[i].sum(1) / b[i].sum(1), [5, 95]))
