import numpy as np, itertools
from protocol import observe
from estimators.local import LocalMap, embed
def best(sols, ty, s):
    return min(sols, key=lambda r: np.linalg.norm((r[0] - ty) / s)) if sols else None
for name, fp in [('Lorenz', 0), ('Rossler', 0)]:
    for noise, spp in itertools.product((0.0, 0.01, 0.03), (50, 200)):
        ds = observe(name, noise=noise, samples_per_period=spp, n_periods=300)
        te = np.array(ds.fixed_points[fp]['eig']); te = te[np.argsort(-te.real)]
        for frac in (1/16, 1/8):
            for k in (60, 200):
                est = LocalMap(ds.t, ds.Y, tau_steps=max(1, int(spp * frac)), k=k, spp=spp)
                r = best(est.find_all(), np.array(ds.fixed_points[fp]['y']), est.s)
                if r is None: print(f"{name:7s} n={noise:<4} spp={spp:<3} tau=T*{frac:.4f} k={k:<3} FAIL"); continue
                ev = r[1][np.argsort(-r[1].real)]
                print(f"{name:7s} n={noise:<4} spp={spp:<3} tau=T*{frac:.4f} k={k:<3} loc={np.linalg.norm((r[0]-ds.fixed_points[fp]['y'])/est.s):.3f} eig_rel={np.round(np.abs(ev-te)/np.abs(te),3)}", flush=True)
