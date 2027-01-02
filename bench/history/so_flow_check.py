"""So-transform on flows via the time-tau map; flow eigenvalues = log(mu)/tau. Full state, 300 periods."""
import numpy as np
from scipy.optimize import linear_sum_assignment
from protocol import observe
from estimators.so_transform import peaks
for name in ('Lorenz', 'Rossler', 'Chua'):
    for noise in (0., .01):
        ds = observe(name, noise=noise, samples_per_period=50, n_periods=300); h = np.median(np.diff(ds.t)); sd = ds.Y.std(0)
        for lag in (3, 6, 12):
            sol = peaks(ds.Y, top=5, lag=lag, n_rand=20)
            for j, p in enumerate(ds.fixed_points):
                d = [np.linalg.norm((x - p['y']) / sd) for x, _, _ in sol]; b = int(np.argmin(d))
                t = np.asarray(p['eig']); e = np.log(sol[b][1].astype(complex)) / (lag * h); C = abs(t[:, None] - e[None]); r, c = linear_sum_assignment(C)
                print(f'{name:8s} noise {noise} lag {lag:2d} fp{j} peak#{b+1} loc {d[b]:.3f} eigerr {np.round(C[r, c] / abs(t), 3)}', flush=True)
