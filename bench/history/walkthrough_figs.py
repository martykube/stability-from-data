import numpy as np, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.signal import savgol_filter as sg
from protocol import observe
from estimators.local import Local
from predictor import quad
O = sys.argv[1]; I, M, G, A, B = '#1f2328', '#656d76', '#d8dde3', '#0d7680', '#c0612b'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': M, 'axes.labelcolor': I, 'xtick.color': M, 'ytick.color': M, 'axes.spines.top': False, 'axes.spines.right': False})
x = np.array([.00703, -.03513, .03513]); D = {}
for z in (0., .01):
    ds = observe('Rossler', noise=z, samples_per_period=100, n_periods=300, seed=0); e = Local(ds.t, ds.Y, k=120, weight='gauss', fit='quad', deriv='sg', spp=100); D[z] = ds, e
def path(e, c, n):
    P = [np.array(c, float)]; E = []
    for _ in range(n): a, b = e.fit_affine(P[-1]); E.append(np.linalg.eigvals(a)); P.append(np.linalg.solve(a, -b))
    return np.array(P), E
ds, e = D[0.]; c0 = [3., -3., 1.]; P, E = path(e, c0, 5)
f, a = plt.subplots(1, 2, figsize=(10, 4.4)); a[0].plot(ds.Y[:12000, 0], ds.Y[:12000, 1], color=G, lw=.4)
for c, col, lab in ((P[0], B, 'first 120 neighbours'), (P[4], A, 'final 120 neighbours')): _, i = e.neighbours(c); a[0].plot(*ds.Y[i, :2].T, '.', color=col, ms=5, label=lab)
a[0].plot(*x[:2], '+', color=I, ms=12, mew=2, label='true fixed point'); a[0].set(xlabel='x', ylabel='y', title='1-2. Region and neighbours'); a[0].legend(frameon=False, loc='upper left', fontsize=9); a[0].set_aspect('equal')
for z, col in ((0., A), (.01, B)):
    Q, _ = path(D[z][1], c0, 11 if z else 5); a[1].semilogy(np.linalg.norm((Q - x) / D[z][1].s, axis=1), '-o', color=col, lw=2, ms=6, label='no noise' if not z else '1% noise')
a[1].set(xlabel='Newton step', ylabel='distance from true point (std)', title='3-4. Fit, step, repeat'); a[1].legend(frameon=False); a[1].grid(color=G, lw=.6); f.tight_layout(); f.savefig(O + '/steps.png', dpi=150)
f, a = plt.subplots(1, 2, figsize=(10, 4), sharey=True); W = (5, 7, 9, 13, 17)
for q, z in zip(a, (0., .01)):
    d_, e_ = D[z]; e_.k = 480 if z else 120; d, i = e_.neighbours(x); w = np.exp(-(d / (.5 * d.max())) ** 2); R = []
    for v in W: ev = np.linalg.eigvals(quad(d_.Y[i], sg(d_.Y, v, 3, deriv=1, delta=d_.dt, axis=0)[i], x, e_.s, w)[0]); R.append([abs(ev[np.argmin(ev.real)] + 5.68698) / 5.687 * 100, abs(ev[np.argmax(ev.imag)] - (.09700 + .99519j)) / 1. * 100])
    R = np.array(R); print(z, R.round(4)); q.semilogy(W, R[:, 0], '-o', color=B, lw=2, ms=6, label='real eigenvalue'); q.semilogy(W, R[:, 1], '-o', color=A, lw=2, ms=6, label='complex pair')
    q.set(xlabel='smoothing window (samples)', title='No noise, 120 neighbours' if not z else '1% noise, 480 neighbours', xticks=W); q.grid(color=G, lw=.6)
a[0].set_ylabel('relative error (%)'); a[0].legend(frameon=False); f.tight_layout(); f.savefig(O + '/window.png', dpi=150)
