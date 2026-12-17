"""Does the confidence radius (confidence.py) cover the truth? All 59 DEVELOPMENT systems, noise 0 / 1 / 3 %, 2 seeds,
LQN candidates as in rematch.py (window 13, k 480, hover, >= 3 votes of 40), fair points only.
-> results/confidence-calibration.{csv,txt}. One row per true eigenvalue of every found point."""
import os, itertools, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import csv, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
from scan import find_candidates
from scoring import pair, RADIUS, share
from confidence import confidence
warnings.filterwarnings('ignore'); B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}; NAMES = sorted({r['system'] for r in B} - held_out())


def job(a):
    name, z, seed = a; out = []
    try:
        ds = observe(name, noise=z, samples_per_period=100, n_periods=300, seed=seed); s = ds.Y.std(0)
        C = [c for c in find_candidates(ds.Y, ds.dt, 13, 480, 25, 40, 0, settle='hover') if c[1] >= 3]
        for j, p in enumerate(ds.fixed_points):
            if (name, j) not in FAIR or not C: continue
            y, te = np.array(p['y']), np.array(p['eig'], complex); d = [np.linalg.norm((c[0] - y) / s) for c in C]
            if min(d) >= RADIUS: continue
            r = confidence(ds.t, ds.Y, C[int(np.argmin(d))][0], seed=seed); e = pair(te, r['eig'])
            ix = [list(r['eig']).index(v) for v in e]
            for q, (tv, ev, i) in enumerate(zip(te, e, ix)):
                out.append(dict(system=name, noise=z, seed=seed, point=j, k=q, true_re=tv.real, true_im=tv.imag, est_re=ev.real, est_im=ev.imag,
                                err=abs(ev - tv), size=abs(tv), scatter=r['scatter'][i], bias=r['bias'][i],
                                **{f'w{w}_re': r['windows'][w][i].real for w in r['windows']}, **{f'w{w}_im': r['windows'][w][i].imag for w in r['windows']}))
    except Exception as ex: print(name, z, seed, 'FAILED', ex, flush=True)
    return out


if __name__ == '__main__':
    with ProcessPoolExecutor(14) as ex: d = pd.DataFrame(sum(ex.map(job, itertools.product(NAMES, (0., .01, .03), (3, 4))), []))
    d.to_csv('../results/confidence-calibration.csv', index=False)
    lines = []
    for z, g in d.groupby('noise'):
        lines.append(f'noise {z:.0%}: {len(g)} eigenvalues of {g.groupby(["system", "seed", "point"]).ngroups} found points')
        for lab, rad in (('scatter only', g.scatter), ('bias only', g.bias), ('larger of the two', np.maximum(g.scatter, g.bias)), ('sum', g.scatter + g.bias)):
            a, lo, hi = share(g.err <= rad, g.system); lines.append(f'   {lab:18s} covers the truth {a:4.0%} [{lo:.0%}-{hi:.0%}]   median radius / |eig| {np.median(rad / g["size"]):.2f}')
    open('../results/confidence-calibration.txt', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
