"""Is the LQN gain just because many benchmark vector fields ARE quadratic? Classify each system by whether a
global quadratic (or cubic) polynomial reproduces its exact right-hand side on attractor points, then split sweep 3."""
import os, sys, warnings, numpy as np, pandas as pd, itertools
warnings.filterwarnings('ignore'); H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import dysts.flows as F
from protocol import observe
d = pd.read_csv(os.path.join(H, '..', 'results', 'sweep3.csv')); d['found'] = d.found.astype(str) == 'True'; d['good'] = d.found & (d.eig_rel_max < .1)
cls = {}
for s in sorted(d.system.unique()):
    m = getattr(F, s)(); Y = observe(s, noise=0., samples_per_period=50, n_periods=40, seed=0).Y
    Y = Y[np.random.default_rng(0).choice(len(Y), min(1500, len(Y)), replace=False)]; Z = (Y - Y.mean(0)) / Y.std(0)
    D = np.array([np.asarray(m.rhs(y, 0.), float) for y in Y]); D = D / (D.std(0) + 1e-300); n = Z.shape[1]; cls[s] = 'non-polynomial / higher'
    for deg, lab in ((2, 'quadratic'), (3, 'cubic')):
        P = np.stack([np.prod(Z[:, list(c)], axis=1) if c else np.ones(len(Z)) for k in range(deg + 1) for c in itertools.combinations_with_replacement(range(n), k)], 1)
        R = D - P @ np.linalg.lstsq(P, D, rcond=None)[0]
        if np.abs(R).max() < 1e-6: cls[s] = lab; break
pd.Series(cls, name='cls').rename_axis('system').to_csv(os.path.join(H, '..', 'results', 'system-class.csv')); d['cls'] = d.system.map(cls); print(pd.Series(cls).value_counts().to_string())
print(d.drop_duplicates(['system', 'fp']).cls.value_counts().to_string())
e = d[d.estimator.isin(['sg-ols-gauss-k120', 'sg-quad-gauss-k120', 'sg-quad-gauss-k240'])]
print(e.pivot_table(index=['noise', 'cls'], columns='estimator', values='good').round(3).to_string())
print(e[e.found].pivot_table(index=['noise', 'cls'], columns='estimator', values='eig_rel_max', aggfunc='median').round(3).to_string())
rng = np.random.default_rng(0)
for lab, q in (('quadratic', d.cls == 'quadratic'), ('not quadratic', d.cls != 'quadratic')):
    g = d[q & (d.noise == 0)].groupby(['system', 'estimator']).good.mean().unstack(); x = g['sg-quad-gauss-k120'] - g['sg-ols-gauss-k120']
    b = [x.sample(len(x), replace=True, random_state=int(rng.integers(1e9))).mean() for _ in range(2000)]
    print(lab, len(x), 'systems; gain at zero noise', round(x.mean(), 3), np.percentile(b, [2.5, 97.5]).round(3))
