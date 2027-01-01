"""Phase 1 smoke test: protocol -> baseline estimator -> score, on two textbook systems."""
import numpy as np
from protocol import observe, score
from estimators.local_affine import estimate

for name, fp in [('Lorenz', 0), ('Rossler', 0)]:
    for noise in (0.0, 0.01):
        for spp in (50, 200):
            ds = observe(name, noise=noise, samples_per_period=spp, n_periods=300)
            tr = ds.fixed_points[fp]
            x, ev = estimate(ds.t, ds.Y, x0=np.array(tr['y']) + 0.1 * ds.Y.std(0))
            sc = score(x, ev, ds, fp)
            te = np.array(tr['eig']); te = te[np.argsort(-te.real)]; ee = ev[np.argsort(-ev.real)]
            print(f"{name:8s} noise={noise:<5} spp={spp:<4} n={len(ds.t):6d}  loc_err={sc['loc_err']:.4f}  "
                  f"eig true {np.round(te, 3)}  est {np.round(ee, 3)}  rel {np.round(sc['eig_rel_err'], 3)}  type_ok={sc['type_ok']}")
