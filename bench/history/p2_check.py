"""Quick check of the Phase 2 local estimators on Lorenz C- and Rossler inner, full state and scalar delay."""
import numpy as np, itertools, sys
from protocol import observe, score
from estimators.local import Local, embed

def run(ds, fp, est, Y=None, truth_y=None):
    sols = est.find_all()
    ty = np.asarray(truth_y if truth_y is not None else ds.fixed_points[fp]['y'])
    if not sols: return None
    c, ev = min(sols, key=lambda r: np.linalg.norm((r[0] - ty) / est.s))
    te = np.array(ds.fixed_points[fp]['eig']); te = te[np.argsort(-te.real)]; ev = ev[np.argsort(-ev.real)]
    loc = np.linalg.norm((c - ty) / est.s)
    return loc, np.abs(ev - te) / np.abs(te)

for name, fp in [('Lorenz', 0), ('Rossler', 0)]:
    for noise, spp in itertools.product((0.0, 0.01), (50, 200)):
        ds = observe(name, noise=noise, samples_per_period=spp, n_periods=300)
        for theiler, fit, weight in [(0, 'ols', 'knn'), (None, 'ols', 'knn'), (None, 'tls', 'knn'), (None, 'ols', 'gauss'), (None, 'tls', 'gauss')]:
            est = Local(ds.t, ds.Y, k=60, theiler=theiler, fit=fit, weight=weight, spp=spp)
            r = run(ds, fp, est)
            tag = f"{name:7s} n={noise:<4} spp={spp:<3} {'naive' if theiler == 0 else 'theiler'}-{fit}-{weight:5s}"
            print(tag, 'FAIL' if r is None else f"loc={r[0]:.3f} eig_rel={np.round(r[1], 3)}", flush=True)
        # scalar observation, delay embedding (x for Lorenz, x for Rossler), lag = spp/4
        dsx = observe(name, observe=0, noise=noise, samples_per_period=spp, n_periods=300)
        lag = spp // 4; E = embed(dsx.Y[:, 0], 3, lag); tE = dsx.t[(3 - 1) * lag:]
        ystar = dsx.fixed_points[fp]['y'][0]
        est = Local(tE, E, k=60, fit='tls', weight='gauss', spp=spp)
        r = run(dsx, fp, est, truth_y=[ystar] * 3)
        print(f"{name:7s} n={noise:<4} spp={spp:<3} DELAY x(t),m=3 tls-gauss", 'FAIL' if r is None else f"loc={r[0]:.3f} eig_rel={np.round(r[1], 3)}", flush=True)
