"""Prediction made BEFORE any circuit data: straight-line vs LQN on the simulated jerk circuit x''' = -A x'' - x' + |x| - 1.
Existing settings only (k=120, Gaussian weights, Savitzky-Golay window = period/8); nothing is tuned here."""
import os, warnings, multiprocessing as mp
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from scipy.integrate import solve_ivp
from estimators.local import Local
from scan import match
warnings.filterwarnings('ignore'); H = os.path.dirname(os.path.abspath(__file__)); RC = 4.7e-3; FS = 5000.; DT = 1 / FS / RC
def one(a):
    A, z, seed = a; rng = np.random.default_rng(seed); f = lambda t, u: [u[1], u[2], -A * u[2] - u[1] + abs(u[0]) - 1]
    n = 40000; t = np.arange(n + 4000) * DT; Y = solve_ivp(f, (0, t[-1]), [.1 + .01 * rng.standard_normal(), 0, 0], t_eval=t, rtol=1e-9, atol=1e-10, max_step=.05).y.T[4000:]; sd = Y.std(0)
    if len(Y) < n or np.abs(Y).max() > 50: return [dict(A=A, noise=z, seed=seed, error='unbounded')]
    Yn = Y + z * sd * rng.standard_normal(Y.shape); R = []
    for fp in (-1., 1.):
        x = np.array([fp, 0, 0]); J = np.array([[0, 1, 0], [0, 0, 1], [np.sign(fp), -1, -A]]); ev = np.linalg.eigvals(J).astype(complex); re = abs(ev.imag) < 1e-9
        for fit in ('ols', 'quad'):
            e = Local(t[:n], Yn, k=120, weight='gauss', fit=fit, deriv='sg', spp=round(2 * np.pi / 1.083 / DT)); d, i = e.neighbours(x); S = e.find_all(40)
            r = dict(A=A, noise=z, seed=seed, fp=fp, fit=fit, nearest=d.min(), radius=d.max(), across=float(np.mean(Y[i, 0] * fp < 0)), found=False)
            if S:
                c, v, s = min(S, key=lambda q: np.linalg.norm((q[0] - x) / sd)); loc = np.linalg.norm((c - x) / sd)
                if loc < .2 and s >= 3: er = abs(match(ev, np.asarray(v, complex)) - ev) / abs(ev); r.update(found=True, loc=loc, real=er[re].max(), cplx=er[~re].max(), worst=er.max())
            R.append(r)
    return R
if __name__ == '__main__':
    with mp.Pool(8) as p: d = pd.DataFrame(sum(p.map(one, [(A, z, s) for A in (.605, .625, .7, .833) for z in (0., .003, .01) for s in range(3)], chunksize=1), []))
    d.to_csv(os.path.join(H, '..', 'results', 'jerk-prediction.csv'), index=False)
    if 'error' in d: print('failed', d.error.notna().sum()); d = d[d.error.isna()]
    print(d.groupby(['fp', 'noise', 'fit']).agg(n=('found', 'size'), found=('found', 'mean'), loc=('loc', 'median'), real=('real', 'median'), cplx=('cplx', 'median'), worst=('worst', 'median'), radius=('radius', 'median'), nearest=('nearest', 'median'), across=('across', 'mean')).round(4).to_string())
    print(d[(d.fp == -1)].groupby(['A', 'noise', 'fit']).agg(found=('found', 'mean'), worst=('worst', 'median'), radius=('radius', 'median'), across=('across', 'mean')).round(4).to_string())
