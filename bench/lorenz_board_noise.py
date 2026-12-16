"""Before ordering: does LQN beat the straight-line fit on simulated Lorenz-board data at plausible noise?
Full state, 5 kS/s, tau 35.25 ms, 200,000 samples (40 s), white noise as % of each signal's std.
Reference: bare Pico ADC assumed 1.5 LSB over +-11 V = 8 mV = about 0.25 %; averaging 10 readings per sample -> about 0.08 %.
'current' = existing settings (k 120, rule-of-thumb window). Other k/window rows are exploratory, not a tuned result."""
import os, warnings, multiprocessing as mp
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd; from scipy.integrate import solve_ivp
from estimators.local import Local; from scan import match
warnings.filterwarnings('ignore'); H = os.path.dirname(os.path.abspath(__file__)); DT = 2e-4/35.25e-3; N = 200000; c0 = np.sqrt(72.)
F = {'O': np.zeros(3), 'C+': np.array([c0, c0, 27]), 'C-': np.array([-c0, -c0, 27])}
J = lambda p: np.array([[-10, 10, 0], [28-p[2], -1, -p[0]], [p[1], p[0], -8/3]])
class Fast(Local):
    def neighbours(self, c):      # same greedy one-per-pass rule as Local.neighbours, with a mask instead of a pairwise loop
        d, i = self.tree.query(c/self.s, min(len(self.Z), self.k*40)); m = bytearray(len(self.Z)); h = self.theiler; kd, ki = [], []
        for dd, ii in zip(d.tolist(), i.tolist()):
            if not m[ii]:
                kd.append(dd); ki.append(ii); lo, hi = max(0, ii-h), min(len(m), ii+h+1); m[lo:hi] = b'\x01'*(hi-lo)
                if len(ki) == self.k: break
        return np.array(kd), np.array(ki)
def one(a):
    z, s, k, spp = a; g = np.random.default_rng(s); t = np.arange(N)*DT
    Y = solve_ivp(lambda t, u: [10*(u[1]-u[0]), u[0]*(28-u[2])-u[1], u[0]*u[1]-8/3*u[2]], (0, 20+t[-1]), g.normal(0, 5, 3)+[0, 0, 25], t_eval=20+t, rtol=1e-9, atol=1e-10).y.T
    sd = Y.std(0); Yn = Y+z*sd*g.standard_normal(Y.shape); out = []
    for fit in ('ols', 'quad'):
        S = Fast(t, Yn, k=k, weight='gauss', fit=fit, deriv='sg', spp=spp).find_all(40)
        for n, p in F.items():
            ev = np.linalg.eigvals(J(p)).astype(complex); c = [q for q in S if q[2] >= 3 and np.linalg.norm((q[0]-p)/sd) < .2]; r = dict(noise=z, seed=s, k=k, spp=spp, fit=fit, fp='O' if n == 'O' else 'C', found=bool(c), worst=np.nan, fast=np.nan)
            if c: q = min(c, key=lambda q: np.linalg.norm((q[0]-p)/sd)); e = abs(match(ev, np.asarray(q[1], complex))-ev)/abs(ev); r.update(worst=e.max(), fast=e[np.argmin(ev.real)])
            out.append(r)
    return out
if __name__ == '__main__':
    g = np.random.default_rng(0); Y = np.cumsum(g.standard_normal((20000, 3)), 0); A, B = (c(np.arange(20000.), Y, k=60, deriv='sg', spp=112) for c in (Local, Fast))
    assert all(np.array_equal(A.neighbours(Y[j])[1], B.neighbours(Y[j])[1]) for j in range(0, 20000, 2000)); print('neighbour check OK', flush=True)
    jobs = [(z, s, k, spp) for z in (0., .0008, .0025, .005, .01) for k in (120, 500, 2000) for spp in (64, 112, 224) for s in range(3)]
    with mp.Pool(14) as p: d = pd.DataFrame(sum(p.imap_unordered(one, jobs), []))
    d.to_csv(os.path.join(H, '..', 'results', 'lorenz-board-noise.csv'), index=False); d['good'] = d.worst < .1
    q = d.groupby(['fp', 'noise', 'k', 'spp', 'fit']).agg(found=('found', 'mean'), good=('good', 'mean'), worst=('worst', 'median'), fast=('fast', 'median')).reset_index()
    print('CURRENT SETTINGS (k 120, spp 112)'); print(q[(q.k == 120) & (q.spp == 112)].round(3).to_string(index=False))
    print('\nBEST-OF-GRID per method (optimistic: picked knowing the answer)'); print(q.sort_values(['good', 'found', 'worst'], ascending=[False, False, True]).groupby(['fp', 'noise', 'fit']).head(1).sort_values(['fp', 'noise', 'fit']).round(3).to_string(index=False))
