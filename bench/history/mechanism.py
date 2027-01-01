"""Why is the real eigenvalue of a saddle focus harder? Hypothesis: the neighbourhood the data provides is thin
along the real eigenvector (the direction the flow contracts/expands fastest) relative to the complex plane.
For each benchmark saddle focus: noise 0, 100 samples/period, seed 0; take the k=30 Theiler neighbours of the
TRUE fixed point; express them in the true eigenbasis; thinness = spread along the real eigenvector / spread in
the complex plane. Compare with the sweep-2 errors (sg-ols-gauss-k30, same condition)."""
import csv, json, os, sys, warnings, multiprocessing as mp
import numpy as np, pandas as pd
from scipy.stats import spearmanr
warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from protocol import observe
from estimators.local import Local
from truth.dysts_fixed_points import fd_jac

def one(args):
    system, fp = args
    import dysts.flows as F
    m = getattr(F, system)()
    ds = observe(system, noise=0.0, samples_per_period=100, n_periods=300, seed=0)
    x = np.asarray(ds.fixed_points[fp]['x'])
    J = fd_jac(lambda v: np.asarray(m.rhs(v, 0.0), float), x)
    ev, V = np.linalg.eig(J)
    est = Local(ds.t, ds.Y, k=30, weight='gauss', deriv='sg', spp=100)
    _, idx = est.neighbours(x)
    C = np.linalg.solve(V, (est.P[idx] - x).T).T              # coordinates in the eigenbasis
    isr = np.abs(ev.imag) < 1e-9
    if isr.sum() != 1: return None
    r = np.sqrt(np.mean(np.abs(C[:, isr]) ** 2)) * np.linalg.norm(V[:, isr])
    c = np.sqrt(np.mean(np.abs(C[:, ~isr]) ** 2, axis=0)).mean() * np.linalg.norm(V[:, ~isr][:, 0])
    return dict(system=system, fp=fp, thin=float(r / c), lam_r=float(ev[isr].real[0]),
                ratio_fast=float(abs(ev[isr].real[0]) / abs(ev[~isr].real[0])))

if __name__ == '__main__':
    bs = [r for r in csv.DictReader(open(os.path.join(H, 'truth', 'benchmark_set.csv'))) if r['kind'] == 'saddle-focus' and r['dim'] == '3']
    from protocol import held_out; bs = [r for r in bs if r['system'] not in held_out()]
    with mp.Pool(8) as p: res = [r for r in p.map(one, [(r['system'], int(r['fp'])) for r in bs]) if r]
    m = pd.DataFrame(res)
    d = pd.read_csv(os.path.join(H, '..', 'results', 'sweep2.csv'))
    d = d[(d.estimator == 'sg-ols-gauss-k30') & (d.noise == 0) & (d.spp == 100) & (d.seed == 0) & (d.found.astype(str) == 'True')]
    j = m.merge(d[['system', 'fp', 'real_rel', 'cplx_rel']], on=['system', 'fp'])
    j['asym'] = np.log(j.real_rel / j.cplx_rel)
    print(len(j), '3-D saddle-foci with estimates')
    print('median thinness (real spread / complex-plane spread):', round(j.thin.median(), 3))
    print('spearman(thinness, real_rel)        ', spearmanr(j.thin, j.real_rel))
    print('spearman(thinness, log real/cplx)   ', spearmanr(j.thin, j.asym))
    print('spearman(|lr|/|Re lc|, log real/cplx)', spearmanr(j.ratio_fast, j.asym))
    j.to_csv(os.path.join(H, '..', 'results', 'mechanism.csv'), index=False)
