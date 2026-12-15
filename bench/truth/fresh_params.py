"""STRONGER TEST, specified 2026-12-15 and NOT yet run: all 90 benchmark systems at new parameter values.
  fresh_params.py --check          plumbing check on development systems only, with a throwaway seed
  SFD_FINAL=1 fresh_params.py      the real thing, run ONCE after every method is frozen and committed
Each nonzero parameter is multiplied by an independent U(0.9, 1.1). Up to 20 draws per system; the first whose
trajectory stays bounded and keeps moving (late std between 0.2x and 5x the original in every coordinate) is kept.
That rule uses the trajectory only, never fixed points or any estimator. Truth and the inclusion criteria of
select.py (1-8 fixed points, all hyperbolic, saddle type, within 0.5 std) are then applied unchanged."""
import os, sys, json, warnings, multiprocessing as mp
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.dirname(H)]; warnings.filterwarnings('ignore')
import pandas as pd
from scipy.optimize import root
from scipy.spatial import cKDTree
from dysts_fixed_points import fd_jac, classify
SEED = 20261216

def traj(m, n=6000):
    X = m.make_trajectory(n, pts_per_period=50, method='LSODA', rtol=1e-9, atol=1e-9)
    return X[n // 3:] if X is not None and np.isfinite(X).all() and len(X) == n else None

def draw(a):
    import dysts.flows as F
    name, seed = a; X0 = traj(getattr(F, name)())
    if X0 is None: return dict(name=name, skipped='original failed')
    rng = np.random.default_rng([seed, sum(ord(c) * 31 ** i for i, c in enumerate(name)) % 2**32])
    for k in range(20):
        m = getattr(F, name)(); new = {}
        for p, v in m.params.items():
            v = np.asarray(v, float); w = v * rng.uniform(.9, 1.1, v.shape); new[p] = float(w) if w.ndim == 0 else w.tolist()
            m.params[p] = new[p]; setattr(m, p, new[p] if w.ndim == 0 else w)
        try: X = traj(m)
        except Exception: continue
        if X is None: continue
        q = X[-1500:].std(0) / (X0.std(0) + 1e-300)
        if (q > .2).all() and (q < 5).all(): break
    else: return dict(name=name, skipped='no usable draw')
    o = getattr(F, name)(); v = X[-1]; changed = not np.allclose(np.asarray(o.rhs(v, 0.), float), np.asarray(m.rhs(v, 0.), float), rtol=1e-9)   # did the new values reach the equations?
    if not changed: return dict(name=name, skipped='parameters had no effect')
    f = lambda x: np.asarray(m.rhs(np.asarray(x, float), 0.), float); s = X.std(0); lo, hi = X.min(0), X.max(0); R = np.random.default_rng(0); found = []
    for x0 in [np.zeros(len(s)), X.mean(0), *X[R.choice(len(X), 120, replace=False)], *(lo - .5 * (hi - lo) + R.random((80, len(s))) * 2 * (hi - lo))]:
        try: x = root(f, x0, tol=1e-13).x
        except Exception: continue
        if np.isfinite(x).all() and np.linalg.norm(f(x) / s) < 1e-8 and (abs(x - X.mean(0)) <= 20 * (hi - lo) + 10).all() and not any(np.linalg.norm((x - y) / s) < 1e-5 for y in found): found.append(x)
    T = cKDTree(X / s); fps = []
    for x in found:
        J = fd_jac(f, x)
        if not np.isfinite(J).all(): continue          # not differentiable there: no eigenvalues to score
        ev = np.linalg.eigvals(J); kind, nu = classify(ev, 1e-7); fps.append(dict(x=x.tolist(), eig_re=ev.real.tolist(), eig_im=ev.imag.tolist(), kind=kind, n_unstable=nu, dist_to_attractor=float(T.query(x / s)[0])))
    ok = 1 <= len(fps) <= 8 and all(p['kind'] != 'nonhyperbolic' for p in fps)
    return dict(name=name, draws=k + 1, params=new, fixed_points=fps, use=[i for i, p in enumerate(fps) if ok and p['kind'] in ('saddle', 'saddle-focus') and p['dist_to_attractor'] < .5])

if __name__ == '__main__':
    sp = pd.read_csv(os.path.join(H, 'split.csv')); final = os.environ.get('SFD_FINAL') == '1' and '--check' not in sys.argv
    if not final and '--check' not in sys.argv: sys.exit('Refusing: methods must be frozen first. Use --check, or SFD_FINAL=1 for the one final run.')
    names = list(sp.system) if final else list(sp[sp.split == 'dev'].system)[:16]
    with mp.Pool(8) as p: R = p.map(draw, [(n, SEED if final else 1) for n in names], chunksize=1)
    print(len(R), 'systems;', sum('skipped' not in r for r in R), 'usable;', sum(len(r.get('use', [])) for r in R), 'fixed points;', [(r['name'], r['skipped']) for r in R if 'skipped' in r])
    if final: json.dump(R, open(os.path.join(H, 'fresh_params.json'), 'x'), indent=1)
