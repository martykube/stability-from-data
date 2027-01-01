"""Does a shorter derivative window remove the real-eigenvalue error across the benchmark? LQN fit AT the true
fixed point (accuracy only), noise 0, 100 samples/period, k=120, windows 5 and 13, central difference for reference."""
import os, sys, warnings, multiprocessing as mp
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from scipy.signal import savgol_filter as sg
from scipy.optimize import linear_sum_assignment
from protocol import observe
from estimators.local import Local
from predictor import quad
H = os.path.dirname(os.path.abspath(__file__)); warnings.filterwarnings('ignore')
B = pd.read_csv(os.path.join(H, 'truth', 'benchmark_set.csv'))
if os.environ.get('SFD_FINAL') != '1':
    from protocol import held_out; B = B[~B.system.isin(held_out())]
def one(a):
    s, noise = a; ds = observe(s, noise=noise, samples_per_period=100, n_periods=300, seed=0); e = Local(ds.t, ds.Y, k=120, weight='gauss', deriv='sg', spp=100); R = []
    for r in B[B.system == s].itertuples():
        x = np.array(ds.fixed_points[r.fp]['y']); t = np.array(ds.fixed_points[r.fp]['eig'], complex); d, i = e.neighbours(x); w = np.exp(-(d / (.5 * d.max())) ** 2)
        for win in (5, 7, 13, 25):
            ev = np.linalg.eigvals(quad(ds.Y[i], sg(ds.Y, win, 3, deriv=1, delta=ds.dt, axis=0)[i], x, e.s, w)[0]); C = abs(t[:, None] - ev[None]); a_, b_ = linear_sum_assignment(C); err = C[a_, b_] / abs(t); re = abs(t.imag) < 1e-9
            R.append(dict(system=s, fp=r.fp, kind=r.kind, noise=noise, win=win, real=err[re].max() if re.any() else np.nan, cplx=err[~re].max() if (~re).any() else np.nan, worst=err.max(), lamwin=abs(t).max() * ds.dt * win))
    return R
if __name__ == '__main__':
    with mp.Pool(8) as p: d = pd.DataFrame(sum(p.map(one, [(s, z) for s in sorted(B.system.unique()) for z in (0., .01)], chunksize=1), []))
    d.to_csv(os.path.join(H, '..', 'results', 'window-check.csv'), index=False); q = pd.read_csv(os.path.join(H, '..', 'results', 'system-class.csv')).set_index('system').cls; d['cls'] = d.system.map(q)
    d['ok'] = d.worst < .1; f = d[(d.kind == 'saddle-focus') & d.real.notna() & d.cplx.notna()]
    print(len(f) // 8, 'saddle-foci'); print(f.groupby(['noise', 'win']).agg(real=('real', 'median'), cplx=('cplx', 'median'), real_worse=('real', lambda v: (v > f.loc[v.index, 'cplx']).mean())).round(4).to_string())
    print('share with every eigenvalue <10%'); print(d.pivot_table(index=['noise', 'win'], columns='cls', values='ok').round(3).assign(all=d.groupby(['noise', 'win']).ok.mean().round(3)).to_string())
    z = d[(d.noise == 0) & (d.win == 13)]; print('win 13, noise 0: share ok by |lam|max*window'); print(z.groupby(pd.cut(z.lamwin, [0, 1, 2, 4, 8, 1e9])).ok.agg(['mean', 'size']).round(3).to_string())
