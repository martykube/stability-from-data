"""Data for a rule that picks k (neighbours per fit) from the record, on the 59 DEVELOPMENT systems only.
Locate candidates as the scanner does (k 480, both smoothed, hover, >= 3 votes of 40), then refit each candidate
at every k in KS, settling again from the candidate. Per (record, true point, k): errors against truth, the patch
radius (k-th neighbour, in std units) and the noise level estimated from the record (raw minus smoothed, in std
units). A rule is then a function of what the data show (radius, noise estimate, how the eigenvalues move with k),
compared offline with fixed k 480 and the best k in hindsight: bench/k_rule_analyse.py.
-> results/k_rule.csv"""
import os, sys, itertools, warnings, json
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import csv, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
from estimators.local import Local
from scan import find_candidates
from scoring import score_run
warnings.filterwarnings('ignore')
B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}
NAMES = sorted({r['system'] for r in B} - held_out())
KS = tuple(int(x) for x in os.environ.get('SFD_KS', '120,240,480,960,1920').split(',')); NOISE = (0., .01, .03); TURNS = (100, 300, 1000); SPP = 100; WINDOW = 13; GAP = 25


def job(a):
    name, z, turns, seed = a
    ds = observe(name, noise=z, samples_per_period=SPP, n_periods=turns, seed=seed)
    sd = ds.Y.std(0); T = [(np.array(p['y']), np.array(p['eig'], complex)) for p in ds.fixed_points]
    C = [c for c in find_candidates(ds.Y, ds.dt, WINDOW, 480, GAP, 40, 0, settle='hover', eig=True) if c[1] >= 3]
    if not C: return []
    out = []
    for k in KS:
        if k > len(ds.Y) // 5: continue
        e = Local(ds.t, ds.Y, k=k, theiler=GAP, weight='gauss', fit='quad', deriv='both', window=WINDOW, settle='hover')
        h = (len(ds.Y) - len(e.P)) // 2                            # the smoother drops h samples at each end
        sigma = float(np.median(np.std(ds.Y[h:h + len(e.P)] - e.P, 0) / e.s))   # noise estimate: what the smoother removed, std units
        K, R = [], []
        for p, v, _ in C:
            r = e.iterate(p)
            q, w = (r if r is not None else (p, np.linalg.eigvals(e.fit_affine(p)[0])))
            K.append((q, v, w)); R.append(float(e.neighbours(q)[0].max()))
        rows, _ = score_run(K, T, sd)
        # which candidate each true point was matched to, to carry its radius and eigenvalues
        P = np.array([c[0] for c in K]); D = np.linalg.norm((P[:, None] - np.array([t[0] for t in T])[None]) / sd, axis=2)
        for j, row in enumerate(rows):
            if (name, row['point']) not in FAIR or not row['found']: continue
            i = int(D[:, j].argmin())
            out.append(dict(system=name, noise=z, turns=turns, seed=seed, point=row['point'], k=k, worst=row['worst'],
                            growth=row['growth'], type_ok=row['type_ok'], loc=row['loc'], radius=R[i], sigma=sigma,
                            eig=json.dumps([[float(x.real), float(x.imag)] for x in K[i][2]])))
    return out


if __name__ == '__main__':
    J = list(itertools.product(NAMES, NOISE, TURNS, (3,)))
    J.sort(key=lambda a: -a[2])                      # long records first, so the pool ends on short jobs
    with ProcessPoolExecutor(14) as ex:
        d = pd.DataFrame(sum(ex.map(job, J), []))
    d.to_csv(os.environ.get('SFD_OUT', '../results/k_rule.csv'), index=False)
    print(len(d), 'rows;', d.groupby(['noise', 'turns']).size().to_string())
