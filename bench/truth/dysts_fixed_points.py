"""Phase 1 ground truth: every fixed point of every autonomous dysts flow, with its Jacobian eigenvalues.

For each system: simulate the attractor, multi-start a root finder from the attractor, its bounding box
and the origin, polish with Newton, deduplicate, and record eigenvalues, stability type, and how close the
attractor comes to the point (a fixed point the trajectory never visits can't be estimated from data).
Writes truth/dysts_fixed_points.json. Run: .venv/bin/python bench/truth/dysts_fixed_points.py [names...]
"""
import json, os, sys, time, warnings, multiprocessing as mp
import numpy as np
from scipy.optimize import root
from scipy.spatial import cKDTree

warnings.filterwarnings('ignore')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dysts_fixed_points.json')


def fd_jac(f, x, h=1e-6):
    n = len(x); J = np.empty((n, n))
    for i in range(n):
        e = np.zeros(n); e[i] = h * max(1.0, abs(x[i]))
        J[:, i] = (f(x + e) - f(x - e)) / (2 * e[i])
    return J


def classify(ev, tol=1e-9):
    re = ev.real; n_unst = int((re > tol).sum()); n_zero = int((abs(re) <= tol).sum())
    cplx = bool((abs(ev.imag) > tol).any())
    if n_zero: kind = 'nonhyperbolic'
    elif n_unst == 0: kind = 'stable-focus' if cplx else 'stable-node'
    elif n_unst == len(ev): kind = 'unstable-focus' if cplx else 'unstable-node'
    else: kind = 'saddle-focus' if cplx else 'saddle'
    return kind, n_unst


def analyse(name):
    import dysts.flows as F
    t0 = time.time()
    try:
        m = getattr(F, name)()
        if getattr(m, 'nonautonomous', False): return dict(name=name, skipped='nonautonomous')
        f = lambda x: np.asarray(m.rhs(np.asarray(x, float), 0.0), float)
        x0 = np.asarray(m.ic, float)
        traj = m.make_trajectory(3000, pts_per_period=30, method='LSODA', rtol=1e-9, atol=1e-9)
        if traj is None or not np.all(np.isfinite(traj)): return dict(name=name, skipped='integration failed')
        scale = traj.std(0); scale[scale == 0] = 1.0
        lo, hi = traj.min(0), traj.max(0); span = hi - lo
        rng = np.random.default_rng(0)
        starts = [np.zeros_like(x0), traj.mean(0)] + list(traj[rng.choice(len(traj), 120, replace=False)])
        starts += list(lo - 0.5 * span + rng.random((80, len(x0))) * 2.0 * span)
        jac = (lambda x: np.asarray(m.jac(x, 0.0), float)) if getattr(m, 'has_jacobian', False) else (lambda x: fd_jac(f, x))
        found = []
        for s in starts:
            try:
                r = root(f, s, jac=jac, method='hybr', tol=1e-13)
            except Exception:
                continue
            x = r.x
            if not np.all(np.isfinite(x)) or np.linalg.norm(f(x) / scale) > 1e-8: continue
            if np.any(abs(x - traj.mean(0)) > 20 * span + 10): continue          # far outside: ignore
            if any(np.linalg.norm((x - y) / scale) < 1e-5 for y in found): continue
            found.append(x)
        tree = cKDTree(traj / scale)
        fps = []
        for x in found:
            Jx = jac(x)
            try: Jfd = fd_jac(f, x); jac_check = float(np.abs(Jx - Jfd).max() / (np.abs(Jfd).max() + 1e-12))
            except Exception: jac_check = None
            jac_used = 'analytic' if getattr(m, 'has_jacobian', False) else 'finite-diff'
            if jac_check is not None and jac_check > 1e-4:   # dysts' analytic Jacobian disagrees: trust FD
                Jx = Jfd; jac_used = 'finite-diff (analytic rejected)'
            ev = np.linalg.eigvals(Jx)
            ev = ev[np.argsort(-ev.real)]
            kind, n_unst = classify(ev)
            d, _ = tree.query(x / scale)
            rec = dict(x=x.tolist(), eig_re=ev.real.tolist(), eig_im=ev.imag.tolist(), kind=kind, n_unstable=n_unst,
                       dist_to_attractor=float(d), residual=float(np.linalg.norm(f(x) / scale)), jac_check=jac_check, jac_used=jac_used)
            if len(ev) == 3 and kind == 'saddle-focus':                       # 3-D saddle focus: |Re lc| / |lr|
                c = ev[abs(ev.imag) > 1e-9]; r_ = ev[abs(ev.imag) <= 1e-9]
                if len(c) == 2 and len(r_) == 1 and np.sign(c[0].real) != np.sign(r_[0].real):
                    rec['nu'] = float(abs(c[0].real) / abs(r_[0].real))          # Shilnikov chaos: nu < 1 with lr > 0
                    rec['real_unstable'] = bool(r_[0].real > 0)
            fps.append(rec)
        fps.sort(key=lambda r: r['dist_to_attractor'])
        return dict(name=name, dim=len(x0), params=m.params, has_jacobian=bool(getattr(m, 'has_jacobian', False)),
                    attractor_scale=scale.tolist(), period=getattr(m, 'period', None), n_fixed_points=len(fps),
                    fixed_points=fps, seconds=round(time.time() - t0, 1))
    except Exception as e:
        return dict(name=name, skipped=f'{type(e).__name__}: {e}'[:200])


if __name__ == '__main__':
    from dysts.systems import get_attractor_list
    names = sys.argv[1:] or get_attractor_list()
    with mp.Pool(8, maxtasksperchild=4) as pool:
        res = []
        for r in pool.imap_unordered(analyse, names):
            res.append(r)
            tag = r.get('skipped') or f"{r['n_fixed_points']} fp, " + ', '.join(f"{p['kind']}@{p['dist_to_attractor']:.2f}" for p in r['fixed_points'][:3])
            print(f"{r['name']:32s} {tag}", flush=True)
    if sys.argv[1:] and os.path.exists(OUT):                 # partial rerun: merge into the full table
        old = {r['name']: r for r in json.load(open(OUT))}; old.update({r['name']: r for r in res}); res = list(old.values())
    res.sort(key=lambda r: r['name'])
    json.dump(res, open(OUT, 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    print('wrote', OUT)
