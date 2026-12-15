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
open(sys.argv[1], 'w').write(open('walkthrough_template.html').read().replace('__DATA__', json.dumps(out, ensure_ascii=False)))
