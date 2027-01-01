"""Build the interactive LQN walkthrough page from real runs: walkthrough_page.py OUT.html"""
import json, sys, numpy as np
from protocol import observe
from estimators.local import Local
X = np.array([.00703, -.03513, .03513]); out = {}
for z, n in ((0., 5), (.01, 12)):
    ds = observe('Rossler', noise=z, samples_per_period=100, n_periods=300, seed=0); e = Local(ds.t, ds.Y, k=120, weight='gauss', fit='quad', deriv='sg', spp=100); c = np.array([3., -3., 1.]); S = []
    for _ in range(n):
        A, b = e.fit_affine(c); ev = np.linalg.eigvals(A).astype(complex); ev = ev[np.argsort(-ev.real)]; _, i = e.neighbours(c)
        S.append(dict(c=c.round(4).tolist(), err=float(f'{np.linalg.norm((c - X) / e.s):.3g}'), e=[f'{v.real:.3f}' + (f' {"+" if v.imag > 0 else "−"} {abs(v.imag):.3f}i' if abs(v.imag) > 1e-9 else '') for v in ev], n=ds.Y[i, :2].round(2).tolist())); c = np.linalg.solve(A, -b)
    out['1' if z else '0'] = dict(t=ds.Y[:3500, :2].round(2).tolist(), s=S)
# neighbors by each rule, far from and near the answer; quietest stretch of the part shown as a time series
ds = observe('Rossler', noise=0., samples_per_period=100, n_periods=300, seed=0); N = {}
for g, c in (('far', np.array([3., -3., 1.])), ('near', X)):
    N[g] = dict(c=c.round(3).tolist())
    for m, th in (('plain', 0), ('rule', 25)):
        e = Local(ds.t, ds.Y, k=120, theiler=th, deriv='sg', spp=100); d, i = e.neighbours(c)
        N[g][m] = dict(p=ds.Y[i, :2].round(2).tolist(), v=int(1 + (np.diff(np.sort(i)) > 50).sum()), r=f'{d.max():.2f}')
out['N'] = N; print({g: {m: (N[g][m]['v'], N[g][m]['r']) for m in ('plain', 'rule')} for g in N})
q = int(np.argmin(np.linalg.norm((ds.Y[:2000] - X) / ds.Y.std(0), axis=1))); out['q'] = [max(0, q - 50), min(2000, q + 50)]
open(sys.argv[1], 'w').write(open('walkthrough_template.html').read().replace('__DATA__', json.dumps(out, ensure_ascii=False)))
