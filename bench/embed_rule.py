"""Single-signal (delay) embedding for LQN, on the 59 DEVELOPMENT systems only (3-D systems, first coordinate).
Grid: embedding dimension m in (3, 4) x lag as a multiple r of tau0, the first local minimum of the autocorrelation
(about half the fast period). The mean-period lag used before failed on multi-lobe systems: scan.period_samples
locks onto the slow lobe switching (Arneodo: 3000 samples instead of ~100)., noise 0 / 1 / 3 %,
300 turns, 100 samples per period, seed 3. Pipeline as in the full-state work: patch detector (k 480, hover,
>= 3 votes of 40), then each candidate refitted at the frozen k rule (krule.pick_k). Truth in delay space is the
first coordinate repeated m times; eigenvalues are coordinate-free, the m true ones of a 3-D system are paired with
the best 3 of the m estimated. -> results/embed_rule.csv; summary by bench/embed_rule.py --summary."""
import os, sys, itertools, warnings, json
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import csv, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
from estimators.local import Local, embed
from scan import find_candidates, period_samples
from scoring import score_run, share
from krule import pick_k


def acf(y, most=5000):
    y = (y - y.mean()) / y.std(); n = len(y); f = np.fft.rfft(y, 2 * n); a = np.fft.irfft(f * np.conj(f))[:min(most, n // 4)]
    return a / a[0]


def tau0(y):
    """First local minimum of the autocorrelation (about half the fast oscillation period); its first zero if it has
    no local minimum. The first zero alone fails on multi-lobe systems (Arneodo x: 3567 samples vs a 100-sample period)."""
    a = acf(y); d = np.diff(a); i = np.where((d[:-1] < 0) & (d[1:] >= 0))[0]
    if len(i): return int(i[0] + 1)
    z = np.where(a <= 0)[0]
    return int(z[0]) if len(z) else len(a)


warnings.filterwarnings('ignore')
B = list(csv.DictReader(open('truth/benchmark_set.csv'))); FAIR = {(r['system'], int(r['fp'])) for r in B}
NAMES = sorted({r['system'] for r in B} - held_out())
MS = (3, 4); LAGS = (.125, .25, .5, .75); NOISE = (0., .01, .03); WINDOW = 13; GAP = 25; OUT = '../results/embed_rule.csv'


def job(a):
    name, z = a; out = []
    try:
        ds = observe(name, noise=z, samples_per_period=100, n_periods=300, seed=3)
        if ds.Y.shape[1] != 3: return []
        y = ds.Y[:, 0]; T0 = tau0(y)
        for m, f in itertools.product(MS, LAGS):
            lag = max(1, round(T0 * f)); Y = embed(y, m, lag); t = np.arange(len(Y)) * ds.dt
            truth = [(np.full(m, p['y'][0]), np.array(p['eig'], complex)) for p in ds.fixed_points]; sd = Y.std(0)
            C = [c for c in find_candidates(Y, ds.dt, WINDOW, 480, GAP, 40, 0, settle='hover') if c[1] >= 3]
            K = []
            if C:
                base = Local(t, Y, k=480, theiler=GAP, weight='gauss', fit='quad', deriv='both', window=WINDOW, settle='hover')
                for p, v in C:
                    k = pick_k(t, Y, p, WINDOW, GAP, est=base)
                    e = Local(t, Y, k=k, theiler=GAP, weight='gauss', fit='quad', deriv='both', window=WINDOW, settle='hover')
                    r = e.iterate(p); q = r[0] if r is not None else p
                    K.append((q, v, np.linalg.eigvals(e.fit_affine(q)[0])))
            rows, cnt = score_run(K, truth, sd)
            for row in rows:
                if (name, row['point']) in FAIR:
                    out.append(dict(system=name, noise=z, m=m, lag_frac=f, lag=lag, tau0=T0, point=row['point'], found=row['found'],
                                    worst=row['worst'], growth=row['growth'], type_ok=row['type_ok'], loc=row['loc'],
                                    false=cnt['false'], candidates=cnt['candidates']))
    except Exception as ex: print(name, z, 'FAILED', ex, flush=True)
    return out


def summary():
    d = pd.read_csv(OUT); lines = []
    for z, g in d.groupby('noise'):
        lines.append(f'noise {z:.0%}')
        for (m, f), q in g.groupby(['m', 'lag_frac']):
            a, lo, hi = share(q.found & (q.worst < .1), q.system); fnd = share(q.found, q.system)[0]
            lines.append(f'   m {m}, lag {f:4.2f} tau0 found {fnd:4.0%}   all within 10% {a:4.0%} [{lo:.0%}-{hi:.0%}]   '
                         f'median worst {q.worst.median():6.1%}   false/record {q.groupby("system").false.first().mean():.1f}   (n {len(q)})')
    txt = '\n'.join(lines); open('../results/embed_rule.txt', 'w').write(txt + '\n'); print(txt)


if __name__ == '__main__':
    if '--summary' in sys.argv: summary(); sys.exit()
    J = list(itertools.product(NAMES, NOISE))
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", os.cpu_count()))) as ex: d = pd.DataFrame(sum(ex.map(job, J), []))
    d.to_csv(OUT, index=False); summary()
