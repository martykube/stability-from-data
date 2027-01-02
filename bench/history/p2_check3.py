import numpy as np, itertools
from protocol import observe
from estimators.local import Local
for name, fp in [('Lorenz', 0), ('Rossler', 0), ('Chua', 0)]:
    for noise, spp in itertools.product((0.0, 0.01), (50, 200)):
        ds = observe(name, noise=noise, samples_per_period=spp, n_periods=300)
        te = np.array(ds.fixed_points[fp]['eig']); ty = np.array(ds.fixed_points[fp]['y'])
        for fit, deriv in [('ols', 2), ('tls', 2), ('ols', 'sg'), ('tls', 'sg')]:
            est = Local(ds.t, ds.Y, k=60, fit=fit, weight='gauss', deriv=deriv, spp=spp)
            sols = est.find_all()
            if not sols: print(name, noise, spp, fit, deriv, 'FAIL'); continue
            c, ev = min(sols, key=lambda r: np.linalg.norm((r[0] - ty) / est.s))
            from scipy.optimize import linear_sum_assignment
            C = np.abs(te[:, None] - ev[None, :]); i, j = linear_sum_assignment(C)
            print(f"{name:7s} n={noise:<4} spp={spp:<3} {fit}-{deriv!s:2s} loc={np.linalg.norm((c-ty)/est.s):.3f} eig_rel={np.round(np.abs(ev[j]-te[i])/np.abs(te[i]),3)}", flush=True)
