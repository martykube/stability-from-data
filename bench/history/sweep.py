"""Phase 2 accuracy sweep, first pass: every benchmark fixed point x noise x sampling x estimator.

One dataset per (system, noise, spp, seed); each estimator runs find_all() once and every truth fixed point
of that system in the benchmark set is matched to the nearest estimate. Eigenvalues are matched one-to-one
by minimum total distance (Hungarian), so a wrong-type estimate isn't flattered by sorting.
Output: results/sweep1.csv (one row per truth fixed point x condition x estimator).
Run: .venv/bin/python bench/sweep.py [sweep1|sweep2] [--quick]
"""
import csv, os, sys, time, traceback, warnings, multiprocessing as mp
import numpy as np
from scipy.optimize import linear_sum_assignment

warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from protocol import observe
from estimators.local import Local, LocalMap

CONFIGS = {
    'sweep1': dict(NOISE=[0.0, 0.01], SPP=[50, 200], SEEDS=[0], ESTIMATORS={
        'naive-ols':         lambda ds, spp: Local(ds.t, ds.Y, k=60, theiler=0, spp=spp),
        'theiler-ols-gauss': lambda ds, spp: Local(ds.t, ds.Y, k=60, weight='gauss', spp=spp),
        'map-T16':           lambda ds, spp: LocalMap(ds.t, ds.Y, tau_steps=max(1, spp // 16), k=60, spp=spp),
        'map-T8':            lambda ds, spp: LocalMap(ds.t, ds.Y, tau_steps=max(1, spp // 8), k=60, spp=spp)}),
    'sweep2': dict(NOISE=[0.0, 0.003, 0.01, 0.03], SPP=[25, 50, 100, 200], SEEDS=[0, 1], ESTIMATORS={
        'naive-ols':           lambda ds, spp: Local(ds.t, ds.Y, k=60, theiler=0, spp=spp),
        'sg-ols-gauss-k30':    lambda ds, spp: Local(ds.t, ds.Y, k=30, weight='gauss', deriv='sg', spp=spp),
        'sg-ols-gauss-k60':    lambda ds, spp: Local(ds.t, ds.Y, k=60, weight='gauss', deriv='sg', spp=spp),
        'sg-ols-gauss-k120':   lambda ds, spp: Local(ds.t, ds.Y, k=120, weight='gauss', deriv='sg', spp=spp),
        'sg-tls-gauss-k60':    lambda ds, spp: Local(ds.t, ds.Y, k=60, weight='gauss', fit='tls', deriv='sg', spp=spp),
        'map-T32':             lambda ds, spp: LocalMap(ds.t, ds.Y, tau_steps=max(1, spp // 32), k=60, spp=spp),
        'map-T16':             lambda ds, spp: LocalMap(ds.t, ds.Y, tau_steps=max(1, spp // 16), k=60, spp=spp)}),
    'sweep3': dict(NOISE=[0.0, 0.01], SPP=[50, 100], SEEDS=[0, 1, 2], ESTIMATORS={
        'sg-ols-gauss-k120':   lambda ds, spp: Local(ds.t, ds.Y, k=120, weight='gauss', deriv='sg', spp=spp),
        'sg-ols-gauss-k240':   lambda ds, spp: Local(ds.t, ds.Y, k=240, weight='gauss', deriv='sg', spp=spp),
        'sg-quad-gauss-k120':  lambda ds, spp: Local(ds.t, ds.Y, k=120, weight='gauss', fit='quad', deriv='sg', spp=spp),
        'sg-quad-gauss-k240':  lambda ds, spp: Local(ds.t, ds.Y, k=240, weight='gauss', fit='quad', deriv='sg', spp=spp)}),
    # smooth the positions as well as the velocity? what counts as settled? (2026-12-16)
    'smoothing': dict(NOISE=[0.0, 0.01, 0.03], SPP=[100], SEEDS=[0, 1], ESTIMATORS={
        f'{d}-w{w}-k{k}-{e}': (lambda ds, spp, d=d, w=w, k=k, e=e: Local(ds.t, ds.Y, k=k, weight='gauss', fit='quad', deriv=d, spp=spp, window=w, settle=e))
        for d, w, k, e in (('sg', 13, 120, 'none'), ('sg', 13, 120, 'strict'), ('sg', 13, 120, 'hover'), ('both', 13, 120, 'strict'), ('both', 13, 120, 'hover'),
                           ('both', 13, 480, 'strict'), ('both', 13, 480, 'hover'), ('both', 7, 480, 'hover'))}),
}
CFG = next((a for a in sys.argv[1:] if a in CONFIGS), 'sweep1')
NOISE, SPP, SEEDS, ESTIMATORS = (CONFIGS[CFG][k] for k in ('NOISE', 'SPP', 'SEEDS', 'ESTIMATORS'))
N_PERIODS = 300
FOUND = 0.2          # location error (attractor std units) below which a fixed point counts as found


def bench_points():
    rows = list(csv.DictReader(open(os.path.join(H, 'truth', 'benchmark_set.csv'))))
    by = {}
    for r in rows: by.setdefault(r['system'], []).append(r)
    return by


def match_eigs(te, ee):
    te, ee = np.asarray(te, complex), np.asarray(ee, complex)
    C = np.abs(te[:, None] - ee[None, :])**2       # squared: plain distances can tie (see scoring.py)
    i, j = linear_sum_assignment(C)
    return te[i], ee[j]


def job(args):
    system, pts, noise, spp, seed = args
    out = []
    try:
        ds = observe(system, noise=noise, samples_per_period=spp, n_periods=N_PERIODS, seed=seed)
    except Exception as e:
        return [dict(system=system, noise=noise, spp=spp, seed=seed, error=f'observe: {e}'[:120])]
    for ename, make in ESTIMATORS.items():
        t0 = time.time()
        try:
            est = make(ds, spp); sols = est.find_all()
        except Exception as e:
            sols, est = [], None; err = f'{type(e).__name__}: {e}'[:120]
        else:
            err = ''
        secs = time.time() - t0
        allx = [np.asarray(q['y']) for q in ds.fixed_points]
        sd = ds.Y.std(0)
        def is_true(c): return any(np.linalg.norm((c - x) / sd) < FOUND for x in allx)
        n_true = sum(is_true(r[0]) for r in sols); n_spur = len(sols) - n_true
        n_spur_s3 = sum(1 for r in sols if len(r) > 2 and r[2] >= 3 and not is_true(r[0]))
        n_true_s3 = sum(1 for r in sols if len(r) > 2 and r[2] >= 3 and is_true(r[0]))
        for p in pts:
            fp = int(p['fp']); tr = ds.fixed_points[fp]
            ty = np.asarray(tr['y']); te = np.asarray(tr['eig'], complex)
            row = dict(system=system, fp=fp, kind=p['kind'], dim=p['dim'], dist=p['dist'], nu=p['nu'],
                       noise=noise, spp=spp, seed=seed, estimator=ename, n_found=len(sols), secs=round(secs, 2), error=err,
                       n_true=n_true, n_spurious=n_spur, n_true_support3=n_true_s3, n_spurious_support3=n_spur_s3)
            if sols:
                s = ds.Y.std(0)
                c, ev = min(sols, key=lambda r: np.linalg.norm((r[0] - ty) / s))[:2]
                loc = float(np.linalg.norm((c - ty) / s))
                tm, em = match_eigs(te, ev)
                rel = np.abs(em - tm) / np.maximum(np.abs(tm), 1e-12)
                isr = np.abs(tm.imag) < 1e-9
                row.update(loc_err=loc, found=loc < FOUND, eig_rel_max=float(rel.max()), eig_rel_median=float(np.median(rel)),
                           real_rel=float(rel[isr].max()) if isr.any() else '',
                           cplx_rel=float(rel[~isr].max()) if (~isr).any() else '',
                           type_ok=bool(np.all(np.sign(em.real) == np.sign(tm.real)) and np.all((np.abs(em.imag) > 1e-6) == ~isr)))
            else:
                row.update(found=False)
            out.append(row)
    return out


if __name__ == '__main__':
    by = bench_points()
    from protocol import held_out
    systems = sorted(s for s in by if os.environ.get('SFD_FINAL') == '1' or s not in held_out())
    if '--quick' in sys.argv: systems = systems[:6]
    jobs = [(s, by[s], n, spp, seed) for s in systems for n in NOISE for spp in SPP for seed in SEEDS]
    os.makedirs(os.path.join(H, '..', 'results'), exist_ok=True)
    path = os.path.join(H, '..', 'results', CFG + ('-quick' if '--quick' in sys.argv else '') + '.csv')
    cols = ['system', 'fp', 'kind', 'dim', 'dist', 'nu', 'noise', 'spp', 'seed', 'estimator', 'n_found', 'found', 'loc_err',
            'eig_rel_max', 'eig_rel_median', 'real_rel', 'cplx_rel', 'type_ok', 'secs', 'error',
            'n_true', 'n_spurious', 'n_true_support3', 'n_spurious_support3']
    t0 = time.time(); n = 0
    with open(path, 'w', newline='') as f, mp.Pool(8, maxtasksperchild=2) as pool:
        w = csv.DictWriter(f, cols); w.writeheader()
        for rows in pool.imap_unordered(job, jobs):
            for r in rows: w.writerow({k: r.get(k, '') for k in cols})
            f.flush(); n += 1
            print(f'{n}/{len(jobs)} {rows[0]["system"]} noise={rows[0]["noise"]} spp={rows[0]["spp"]}  {time.time() - t0:.0f}s', flush=True)
    print('wrote', path)
