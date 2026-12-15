"""Can we tell FROM THE DATA ALONE whether an LQN candidate is trustworthy?
Scan each dataset (LQN, k=120, 40 starts), compute truth-free features for every candidate returned (real or spurious),
then label with the truth: good = within 0.2 std of a true fixed point AND every eigenvalue within 10 %.
Evaluation: predictor.py --fit, cross-validated by SYSTEM so no system is in both train and test."""
import os, sys, time, warnings, multiprocessing as mp
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from scipy.optimize import linear_sum_assignment
warnings.filterwarnings('ignore'); H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from protocol import observe
from estimators.local import Local
OUT = os.path.join(H, '..', 'results', 'predictor.csv'); SPP = 100

def rel(a, b):
    """max relative difference of matched eigenvalues, relative to a"""
    C = np.abs(a[:, None] - b[None]); i, j = linear_sum_assignment(C); return float(np.max(C[i, j] / (np.abs(a[i]) + 1e-12)))

def quad(X, D, c, s, w):
    Xc = X - c; n = X.shape[1]; iu = np.triu_indices(n); Q = np.einsum('ki,kj->kij', Xc / s, Xc / s)[:, iu[0], iu[1]]
    M = np.c_[np.ones(len(X)), Xc / s, Q]; sw = np.sqrt(w)[:, None]; co = np.linalg.lstsq(M * sw, D * sw, rcond=None)[0]
    return co[1:n + 1].T / s, co[0], D - M @ co

def features(est, c, ev, sup, rough, rng):
    d, i = est.neighbours(c); X, D, s = est.P[i], est.D[i], est.s; w = np.exp(-(d / (.5 * d.max() + 1e-12)) ** 2); n = X.shape[1]
    A, f0, R = quad(X, D, c, s, w); Z = (X - c) / s; sv = np.linalg.svd(Z * np.sqrt(w)[:, None] / np.sqrt(w.sum()), compute_uv=False)
    B = []; L = []
    for _ in range(40):
        j = rng.integers(0, len(i), len(i))
        try: a, f, _ = quad(X[j], D[j], c, s, w[j]); B.append(rel(ev, np.linalg.eigvals(a))); L.append(np.linalg.norm(np.linalg.solve(a, f) / s))
        except np.linalg.LinAlgError: pass
    f = dict(support=sup, radius=d.max(), nearest=d.min(), thin=sv[-1] / sv[0], smallest_spread=sv[-1], noise_to_spread=rough / (sv[-1] + 1e-12),
             centroid=np.linalg.norm((w[:, None] * Z).sum(0) / w.sum()) / d.max(), resid=np.sqrt((w[:, None] * (R / D.std(0)) ** 2).sum() / w.sum() / n),
             boot_eig=np.median(B) if B else 9e9, boot_loc=np.median(L) if L else 9e9, unstable=float(ev.real.max() > 0), lam_window=float(np.abs(ev).max() * est.h * (max(7, SPP // 8) | 1)))
    for k in (60, 240):
        est.k = k; dd, ii = est.neighbours(c); ww = np.exp(-(dd / (.5 * dd.max() + 1e-12)) ** 2)
        f[f'k{k}_shift'] = rel(ev, np.linalg.eigvals(quad(est.P[ii], est.D[ii], c, s, ww)[0]))
    est.k = 120; return f

def one(a):
    name, noise, seed = a; rows = []
    try:
        ds = observe(name, noise=noise, samples_per_period=SPP, n_periods=300, seed=seed)
        est = Local(ds.t, ds.Y, k=120, weight='gauss', fit='quad', deriv='sg', spp=SPP); rng = np.random.default_rng(0)
        d3 = np.diff(ds.Y, 3, axis=0) / np.sqrt(20); rough = float(np.median(np.abs(d3) / ds.Y.std(0)) / .6745)   # noise estimate from 3rd differences
        for c, ev, sup in est.find_all():
            ev = np.asarray(ev, complex); dist = [np.linalg.norm((c - p['y']) / est.s) for p in ds.fixed_points]; b = int(np.argmin(dist)); err = rel(np.asarray(ds.fixed_points[b]['eig'], complex), ev)
            rows.append(dict(system=name, noise=noise, seed=seed, rough=rough, fp=b, loc=dist[b], eig_err=err, real=dist[b] < .2, good=dist[b] < .2 and err < .1, **features(est, c, ev, sup, rough, rng)))
    except Exception as e: rows.append(dict(system=name, noise=noise, seed=seed, error=repr(e)))
    return rows

def fit():
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.pipeline import make_pipeline; from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import GroupKFold, cross_val_predict; from sklearn.metrics import roc_auc_score
    d = pd.read_csv(OUT); print(len(d), 'rows;', d['error'].notna().sum() if 'error' in d else 0, 'failed datasets'); d = d[d['loc'].notna()].copy()
    q = pd.read_csv(os.path.join(H, '..', 'results', 'system-class.csv')).set_index('system').cls; d['cls'] = d.system.map(q)
    print(d.groupby('noise').agg(candidates=('good', 'size'), real=('real', 'mean'), good=('good', 'mean')).round(3).to_string())
    feats = ['support', 'radius', 'nearest', 'thin', 'smallest_spread', 'noise_to_spread', 'centroid', 'resid', 'boot_eig', 'boot_loc', 'k60_shift', 'k240_shift', 'lam_window']
    X = np.log10(np.clip(d[feats].astype(float), 1e-8, 1e6)); y = d.good.astype(bool).values; g = d.system.values
    print('\nsingle-feature AUC for good (0.5 = useless)'); au = {}
    for f in feats:
        au[f] = [roc_auc_score(y[m], X[f][m]) for m in (np.ones(len(d), bool), (d.noise == 0).values, (d.noise > 0).values)]
    print(pd.DataFrame(au, index=['all', 'noise 0', 'noise 1%']).T.round(3).to_string())
    for lab, m in (('logistic', make_pipeline(StandardScaler(), LogisticRegression(class_weight=None, max_iter=2000))), ('forest', RandomForestClassifier(500, min_samples_leaf=10, random_state=0, n_jobs=8))):
        p = cross_val_predict(m, X, y, groups=g, cv=GroupKFold(10), method='predict_proba')[:, 1]; d['p_' + lab] = p
        print(f'\n{lab}: AUC all {roc_auc_score(y, p):.3f}', *[f'| noise {z}: {roc_auc_score(y[(d.noise == z).values], p[(d.noise == z).values]):.3f}' for z in sorted(d.noise.unique())],
              *[f'| {c}: {roc_auc_score(y[(d.cls == c).values], p[(d.cls == c).values]):.3f}' for c in d.cls.unique()])
        for t in (.5, .8):
            k = p >= t
            for z in sorted(d.noise.unique()): mm = (d.noise == z).values; print(f'  accept p>={t}, noise {z}: accepted {(k & mm).sum()}/{mm.sum()}, good among accepted {y[k & mm].mean() if (k & mm).any() else float("nan"):.3f}, good ones kept {(y & k & mm).sum() / max(1, (y & mm).sum()):.3f}')
    print('\nsimple rule: support>=3 and boot_eig<.1 and k240_shift<.1')
    k = ((d.support >= 3) & (d.boot_eig < .1) & (d.k240_shift < .1)).values
    for z in sorted(d.noise.unique()):
        mm = (d.noise == z).values; print(f'  noise {z}: accepted {(k & mm).sum()}/{mm.sum()}, good among accepted {y[k & mm].mean() if (k & mm).any() else float("nan"):.3f}, good ones kept {(y & k & mm).sum() / max(1, (y & mm).sum()):.3f}')
    d.to_csv(OUT.replace('.csv', '-scored.csv'), index=False)

if __name__ == '__main__':
    if '--fit' in sys.argv: fit(); sys.exit()
    from protocol import held_out; S = sorted(s for s in pd.read_csv(os.path.join(H, 'truth', 'benchmark_set.csv')).system.unique() if os.environ.get('SFD_FINAL') == '1' or s not in held_out()); jobs = [(s, z, sd) for s in S for z in (0., .01) for sd in (0, 1)]
    if '--quick' in sys.argv: jobs = [(s, z, 0) for s in ('Rossler', 'Lorenz', 'Chua', 'Rucklidge') for z in (0., .01)]; OUT = OUT.replace('.csv', '-quick.csv')
    t = time.time(); R = []
    with mp.Pool(8) as p:
        for n, r in enumerate(p.imap_unordered(one, jobs), 1): R += r; print(f'{n}/{len(jobs)} {jobs and r[0]["system"] if r else "-"} {time.time() - t:.0f}s', flush=True); pd.DataFrame(R).to_csv(OUT, index=False)
