"""Broomhead & King (1986) embedding for one signal, against the frozen delay rule (Marty, 2026-12-30).
A long delay window, then SVD down to d dimensions: the window is n = 15 delays spanning r x tau0 (spacing
max(1, round(r tau0 / 14)) samples), centred, projected on its top d right singular vectors (from the record itself).
Grid: r in (0.5, 1, 2) x d in (3, 4, 5), plus the frozen rule (m 3, lag 0.25 tau0) as the control.
Same records and pipeline as bench/embed_rule.py (development 3-D systems, first coordinate, 300 turns, 100 samples a
turn, seed 3, noise 0 / 1 / 3 %; patch detector, then each candidate refitted at the frozen k rule).
Truth: the fixed point's first coordinate repeated through the window, put through the same centring and projection;
eigenvalues are coordinate-free, and the 3 true ones are paired with the best 3 of the d estimated (as embed_rule's
m 4; lenient for d > 3, which the extra eigenvalues columns let us check).
Also saved: the record's singular values (first 8, as a share of the first), so a data-driven choice of d can be
looked at afterwards. -> results/bk_embed_sweep.csv, results/bk_embed_svals.csv, summary results/bk_embed_sweep.txt"""
import os, sys, itertools, warnings, csv
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
from estimators.local import Local, embed
from scan import find_candidates
from scoring import score_run, share
from krule import pick_k
from embed_rule import tau0
warnings.filterwarnings('ignore')
B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}
NAMES = sorted({r['system'] for r in B if r['dim'] == '3'} - held_out())
NDEL = 15; RS = (.5, 1., 2.); DS = (3, 4, 5); NOISE = (0., .01, .03); WINDOW = 13; GAP = 25
OUT = '../results/bk_embed_sweep.csv'; SV = '../results/bk_embed_svals.csv'


def lqn(Y, dt):
    t = np.arange(len(Y)) * dt; K = []
    C = [c for c in find_candidates(Y, dt, WINDOW, 480, GAP, 40, 0, settle='hover') if c[1] >= 3]
    if C:
        base = Local(t, Y, k=480, theiler=GAP, weight='gauss', fit='quad', deriv='both', window=WINDOW, settle='hover')
        for p, v in C:
            k = pick_k(t, Y, p, WINDOW, GAP, est=base)
            e = Local(t, Y, k=k, theiler=GAP, weight='gauss', fit='quad', deriv='both', window=WINDOW, settle='hover')
            r = e.iterate(p); q = r[0] if r is not None else p
            K.append((q, v, np.linalg.eigvals(e.fit_affine(q)[0])))
    return K


def job(a):
    name, z = a; out = []; sv = []
    try:
        ds = observe(name, noise=z, samples_per_period=100, n_periods=300, seed=3)
        y = ds.Y[:, 0]; T0 = tau0(y); x1 = [p['y'][0] for p in ds.fixed_points]
        settings = [('delay', None, 3, max(1, round(.25 * T0)))]
        for r in RS:
            sp = max(1, round(r * T0 / (NDEL - 1)))
            W = embed(y, NDEL, sp); mu = W.mean(0); _, s, Vt = np.linalg.svd(W - mu, full_matrices=False)
            sv.append(dict(system=name, noise=z, r=r, spacing=sp, tau0=T0, **{f's{i + 1}': s[i] / s[0] for i in range(8)}))
            for d in DS: settings.append(('bk', r, d, (sp, mu, Vt[:d])))
        for kind, r, d, par in settings:
            if kind == 'delay':
                Y = embed(y, 3, par); truth = [(np.full(3, v), np.array(p['eig'], complex)) for v, p in zip(x1, ds.fixed_points)]
            else:
                sp, mu, V = par; Y = (embed(y, NDEL, sp) - mu) @ V.T
                truth = [((np.full(NDEL, v) - mu) @ V.T, np.array(p['eig'], complex)) for v, p in zip(x1, ds.fixed_points)]
            try: K = lqn(Y, ds.dt)
            except Exception as ex: print(name, z, kind, r, d, 'FAILED', ex, flush=True); K = []
            rows, cnt = score_run(K, truth, Y.std(0))
            for row in rows:
                if (name, row['point']) in FAIR:
                    out.append(dict(system=name, noise=z, kind=kind, r=r, d=d, point=row['point'], found=row['found'], worst=row['worst'],
                                    growth=row['growth'], type_ok=row['type_ok'], loc=row['loc'], false=cnt['false'],
                                    candidates=cnt['candidates'], eig_true=row['eig_true'], eig_est=row['eig_est']))
    except Exception as ex: print(name, z, 'FAILED', ex, flush=True)
    print(name, z, 'done', flush=True)
    return out, sv


def summary():
    d = pd.read_csv(OUT); lines = []
    # a system that produced no rows would leave the denominator and raise the score: stop instead (failure rule)
    want = len(NAMES[:int(os.environ['FIRST'])] if 'FIRST' in os.environ else NAMES); got = d.system.nunique()
    if got != want: sys.exit(f'{OUT}: {got} systems scored, {want} expected; a missing system must count as misses')
    d['setting'] = np.where(d.kind == 'delay', 'delay m 3, lag 0.25 tau0 (frozen)',
                            'BK  span ' + d.r.map('{:.1f}'.format) + ' tau0, d ' + d.d.astype(str))
    for z, g in d.groupby('noise'):
        lines.append(f'noise {z:.0%}')
        for st, q in g.groupby('setting', sort=False):
            a, lo, hi = share(q.found & (q.worst < .1), q.system); f = share(q.found, q.system)[0]
            lines.append(f'   {st:36s} found {f:4.0%}   all within 10% {a:4.0%} [{lo:.0%}-{hi:.0%}]   median worst {q[q.found].worst.median():6.1%}'
                         f'   false/record {q.groupby("system").false.first().mean():.1f}   (n {len(q)})')
    s = pd.read_csv(SV); lines.append('\nsingular values as a share of the first (median over systems, noise 0 / 1 / 3 %):')
    for (r, z), q in s.groupby(['r', 'noise']):
        lines.append(f'   span {r:.1f} tau0  noise {z:.0%}  ' + '  '.join(f'{q[f"s{i}"].median():.3f}' for i in range(1, 9)))
    txt = '\n'.join(lines); open(OUT.replace('.csv', '.txt'), 'w').write(txt + '\n'); print(txt)


if __name__ == '__main__':
    if '--summary' in sys.argv: summary(); sys.exit()
    names = NAMES[:int(os.environ['FIRST'])] if 'FIRST' in os.environ else NAMES
    J = list(itertools.product(names, NOISE))
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', os.cpu_count()))) as ex: R = list(ex.map(job, J, chunksize=1))
    pd.DataFrame(sum((r[0] for r in R), [])).to_csv(OUT, index=False); pd.DataFrame(sum((r[1] for r in R), [])).to_csv(SV, index=False)
    summary()
