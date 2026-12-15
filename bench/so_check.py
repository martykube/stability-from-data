import numpy as np
from estimators.so_transform import peaks
rng = np.random.default_rng(0); N = 10000
x = np.empty(N); x[0] = .3
for i in range(N - 1): x[i + 1] = 3.9 * x[i] * (1 - x[i])
H = np.empty((N, 2)); H[0] = .1, .1
for i in range(N - 1): H[i + 1] = 1 - 1.4 * H[i, 0] ** 2 + H[i, 1], .3 * H[i, 0]
xs = 1 - 1 / 3.9; h = (-.7 + np.sqrt(.49 + 5.6)) / 2.8
for name, Z, t, ev in [('logistic', x[:, None], np.array([xs]), np.array([2 - 3.9])),
                       ('henon', H[100:], np.array([h, .3 * h]), np.linalg.eigvals([[-2.8 * h, 1], [.3, 0]]))]:
    print(name, 'TRUE', t.round(4), np.sort(ev).round(3))
    for noise in (0, .003, .01):
        for x_, e, c in peaks(Z + noise * Z.std(0) * rng.standard_normal(Z.shape)):
            print(f'  noise {noise}: peak {x_.round(4)} count {c} err/std {np.linalg.norm((x_-t)/Z.std(0)):.4f} eig {np.sort(e).round(3)}')
