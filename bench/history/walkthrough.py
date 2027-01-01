"""Rossler inner fixed point, LQN one step at a time. Prints every number the walkthrough page uses."""
import json, numpy as np
from scipy.signal import savgol_filter as sg
from protocol import observe
from estimators.local import Local
from predictor import quad, rel
out = {}
def eigs(e): e = np.asarray(e, complex); return [f'{v.real:+.4f}{v.imag:+.4f}i' for v in e[np.argsort(-e.real)]]
def split(e, t):
    e = np.asarray(e, complex); r = e[np.argmin(e.real)]; c = e[np.argmax(e.imag)]; tr = t[np.argmin(t.real)]; tc = t[np.argmax(t.imag)]
    return abs(r - tr) / abs(tr), abs(c - tc) / abs(tc)
for noise in (0., .01):
    ds = observe('Rossler', noise=noise, samples_per_period=100, n_periods=300, seed=0); h = ds.dt
    j = int(np.argmin([np.linalg.norm(p['y']) for p in ds.fixed_points])); x = np.array(ds.fixed_points[j]['y']); t = np.array(ds.fixed_points[j]['eig'], complex)
    est = Local(ds.t, ds.Y, k=120, weight='gauss', fit='quad', deriv='sg', spp=100); s = est.s
    print(f'\n=== noise {noise}: n {len(ds.Y)}, h {h:.5f}, std {s.round(3)}, TRUE x* {x.round(4)} eig {eigs(t)}; nearest data point to x*: {est.tree.query(x / s)[0]:.3f} std; window {13*h:.3f} time units, 1/|lr| {1/5.687:.3f}')
    c = np.array([3., -3., 1.]); d, i = est.neighbours(c); print('start', c, 'neighbours', len(i), 'radius', round(d.max(), 3), 'distinct passes (Theiler', est.theiler, ')')
    for it in range(12):
        A, b = est.fit_affine(c); cn = np.linalg.solve(A, -b); st = np.linalg.norm((cn - c) / s); d, i = est.neighbours(c)
        print(f'iter {it}: c {c.round(4)} |err| {np.linalg.norm((c - x) / s):.5f} radius {d.max():.3f} eig {eigs(np.linalg.eigvals(A))} step {st:.2e}')
        c = cn
        if st < 1e-6: break
    S = est.find_all(); print('scan 40 starts:', [(q[0].round(3).tolist(), q[2], round(float(np.linalg.norm((q[0] - x) / s)), 4)) for q in S])
    print('window sweep at the TRUE point (real err, complex err):')
    for w in (5, 7, 9, 13, 17, 25):
        P = sg(ds.Y, w, 3, axis=0) if False else ds.Y; D = sg(ds.Y, w, 3, deriv=1, delta=h, axis=0); row = []
        for k in (60, 120, 240, 480):
            est.k = k; dd, ii = est.neighbours(x); ww = np.exp(-(dd / (.5 * dd.max())) ** 2); e = np.linalg.eigvals(quad(P[ii], D[ii], x, s, ww)[0]); a = split(e, t); row.append(f'k{k}: {a[0]:.3f}/{a[1]:.4f}')
        print('  window', w, '|', ' | '.join(row))
    est.k = 120
# mechanism check across spp: noise-free error of the real eigenvalue vs |lr|*window
print('\nnoise-free, fixed 13-sample window, change sampling:')
for spp in (50, 100, 200, 400):
    ds = observe('Rossler', noise=0., samples_per_period=spp, n_periods=300, seed=0); e = Local(ds.t, ds.Y, k=120, weight='gauss', fit='quad', deriv=2, spp=spp); D = sg(ds.Y, 13, 3, deriv=1, delta=ds.dt, axis=0)
    dd, ii = e.neighbours(x); ii = ii + 1; ww = np.exp(-(dd / (.5 * dd.max())) ** 2); a = split(np.linalg.eigvals(quad(ds.Y[ii], D[ii], x, e.s, ww)[0]), t); print(f'  spp {spp}: |lr|*window = {5.687 * 13 * ds.dt:.2f}  real err {a[0]:.4f} complex err {a[1]:.5f}')
