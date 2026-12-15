"""Fairer direct baselines for kobayashi.py at 1% noise: same data, but smoothing the states AND derivatives
(Savitzky-Golay, several windows) and larger LQN neighbourhoods. All settings printed; none picked using truth."""
import numpy as np
from scipy.signal import savgol_filter as sg
import kobayashi as K
from estimators.local import Local
T = 500000; clean = K.lorenz(T + 20000, 1)
sd0 = clean.std(0)
for nseed in (7, 8, 9):
    Y = (clean + .01 * sd0 * np.random.default_rng(nseed).standard_normal(clean.shape))[:T]; sd = Y.std(0)
    for w in (9, 15, 21, 31):
        S = sg(Y, w, 5, axis=0)[w:-w]; D = sg(Y, w, 5, deriv=1, delta=K.DT, axis=0)[w:-w] / sd
        C = np.linalg.lstsq(K.phi(S / sd), D, rcond=None)[0]; f = lambda q: (K.phi(q[None]) @ C)[0]
        line = []
        for p, ev in zip(K.TRUE, K.TEIG):
            q = K.fsolve(f, p / sd)  # started at truth: scores accuracy only, not detection
            J = np.stack([(f(q + 1e-5*u) - f(q - 1e-5*u)) / 2e-5 for u in np.eye(3)], 1); e = np.linalg.eigvals(J).astype(complex)
            c = abs(ev[:, None] - e[None]); i, j = K.linear_sum_assignment(c); line.append(f'loc {np.linalg.norm(q - p/sd):.4f} max {max(c[i, j] / abs(ev)):.4f}')
        print(nseed, 'cubic smoothed w', w, '| O', line[0], '| C+', line[1], '| C-', line[2], flush=True)
    for w, k in ((15, 120), (15, 1000), (15, 4000), (21, 1000), (21, 4000)):
        S = sg(Y, w, 5, axis=0); est = Local(np.arange(T) * K.DT, S, k=k, weight='gauss', fit='quad', deriv='sg', spp=75, theiler=0)
        est.D = sg(Y, w, 5, deriv=1, delta=K.DT, axis=0); line = []
        for p, ev in zip(K.TRUE, K.TEIG):
            r = est.iterate(p)
            if r is None: line.append('fail'); continue
            e = r[1].astype(complex); c = abs(ev[:, None] - e[None]); i, j = K.linear_sum_assignment(c); line.append(f'loc {np.linalg.norm((r[0]-p)/sd):.4f} max {max(c[i, j] / abs(ev)):.4f}')
        print(nseed, 'LQN smoothed w', w, 'k', k, '| O', line[0], '| C+', line[1], '| C-', line[2], flush=True)
