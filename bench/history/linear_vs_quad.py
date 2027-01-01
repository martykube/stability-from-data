"""Straight vs curved local fit in LQN on clean Rossler, k=120, our neighbour rule: search from (3,-3,1), and Jacobian at the true point."""
import numpy as np
from protocol import observe
from estimators.local import Local
X = np.array([.00703, -.03513, .03513])
for fit in ('ols', 'quad'):
    for seed in range(4):
        ds = observe('Rossler', noise=0., samples_per_period=100, n_periods=300, seed=seed); e = Local(ds.t, ds.Y, k=120, weight='gauss', fit=fit, deriv='sg', spp=100)
        c = np.array([3., -3., 1.]); D = []
        for _ in range(12):
            A, b = e.fit_affine(c); c = np.linalg.solve(A, -b); D.append(np.linalg.norm((c - X) / e.s))
        w = np.linalg.eigvals(e.fit_affine(c)[0]).astype(complex); print(fit, seed, 'distance by step', ' '.join(f'{d:.4f}' for d in D[:5]), '... step 12 %.5f' % D[-1], 'eig', np.round(w[np.argsort(-w.real)], 3))
