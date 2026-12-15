"""Phase 1 observation protocol: turn a dysts system into the data a method gets to see.

observe(name, ...) -> Dataset with times t (physical units), observations Y (n x k), and the truth for the
fixed points in the observed coordinates. Eigenvalues of a flow don't change under a smooth change of
coordinates (including a delay embedding of a generic observable), so the truth eigenvalues carry over;
the fixed-point location is the observed function of the true one.

Knobs (proposal §5): observation ('full' or one variable index), measurement noise as a fraction of each
channel's std, samples per period, record length in periods, seed.
"""
import json, os, warnings
from dataclasses import dataclass, field
import numpy as np

warnings.filterwarnings('ignore')
TRUTH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'truth', 'dysts_fixed_points.json')
_truth = None


def truth(name):
    global _truth
    if _truth is None: _truth = {r['name']: r for r in json.load(open(TRUTH))}
    return _truth[name]


def held_out():
    import csv
    with open(os.path.join(os.path.dirname(TRUTH), 'split.csv')) as f: return {r['system'] for r in csv.DictReader(f) if r['split'] == 'test'}


@dataclass
class Dataset:
    name: str
    t: np.ndarray
    Y: np.ndarray                    # observations, n x k
    observe: object                  # 'full' or the observed variable index
    noise: float
    samples_per_period: int
    n_periods: float
    seed: int
    fixed_points: list = field(default_factory=list)   # truth, in observed coordinates

    @property
    def dt(self): return float(np.median(np.diff(self.t)))


def observe(name, observe='full', noise=0.0, samples_per_period=50, n_periods=200, seed=0, transient_periods=20):
    if name in held_out() and os.environ.get('SFD_FINAL') != '1':
        raise PermissionError(f'{name} is in the held-out test set (bench/truth/split.csv); set SFD_FINAL=1 only for the final scoring')
    import dysts.flows as F
    m = getattr(F, name)()
    rng = np.random.default_rng(seed)
    ic = np.asarray(m.ic, float) * (1 + 1e-3 * rng.standard_normal(len(m.ic)))   # seed-dependent orbit
    n = int((n_periods + transient_periods) * samples_per_period)
    m.ic = ic                        # (dysts 1.0's init_cond argument fails its own isinstance check)
    t, X = m.make_trajectory(n, pts_per_period=samples_per_period, return_times=True,
                             method='LSODA', rtol=1e-10, atol=1e-10)
    k0 = int(transient_periods * samples_per_period)
    t, X = t[k0:] - t[k0], X[k0:]
    Y = X if observe == 'full' else X[:, [observe]]
    Y = Y + noise * Y.std(0) * rng.standard_normal(Y.shape)
    fps = []
    for p in truth(name)['fixed_points']:
        x = np.asarray(p['x'])
        fps.append(dict(p, y=(x if observe == 'full' else x[[observe]]).tolist(),
                        eig=(np.asarray(p['eig_re']) + 1j * np.asarray(p['eig_im'])).tolist()))
    return Dataset(name, t, Y, observe, noise, samples_per_period, n_periods, seed, fps)


def score(est_x, est_eig, ds, fp_index=0):
    """Errors for one estimated fixed point against truth fixed point fp_index (in observed coordinates).
    Location error is scaled by the attractor std; eigenvalues are matched in order of decreasing real part."""
    tr = ds.fixed_points[fp_index]
    scale = ds.Y.std(0)
    loc = float(np.linalg.norm((np.asarray(est_x) - np.asarray(tr['y'])) / scale))
    te = np.array(tr['eig'], complex); ee = np.sort_complex(np.asarray(est_eig, complex))[::-1]
    te = te[np.argsort(-te.real)]; ee = ee[np.argsort(-ee.real)]
    k = min(len(te), len(ee))
    rel = np.abs(ee[:k] - te[:k]) / np.maximum(np.abs(te[:k]), 1e-12)
    return dict(loc_err=loc, eig_rel_err=rel.tolist(), type_ok=bool((np.sign(ee[:k].real) == np.sign(te[:k].real)).all()))
