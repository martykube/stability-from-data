"""Thresholds for scan.record_check, the "not our case" label, set on DEVELOPMENT records and made-up negatives.
Our case: the 59 development systems, full state and one coordinate embedded, at 0, 1 and 3% noise; every one should
come out 'ours'. Not our case: limit cycles (van der Pol, Stuart-Landau), steady (a constant plus noise), trending
(a development record plus a ramp, a random walk). Prints each measure's range per group, and the label counts with
the thresholds in scan.py. -> results/not_our_case.csv"""
import os, itertools, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import csv, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from scipy.integrate import solve_ivp
from protocol import observe, held_out
from estimators.local import embed
from scan import record_check, period_samples
warnings.filterwarnings('ignore')
B = list(csv.DictReader(open('truth/benchmark_set.csv'))); NAMES = sorted({r['system'] for r in B} - held_out())


def measure(Y):
    Y = np.asarray(Y, float); sd = Y.std(0); T = period_samples(Y)
    noise = float(np.median(np.abs(np.diff(Y, 3, axis=0)) / np.sqrt(20) / sd) / .6745)    # as in scan.scan
    return record_check(Y, T, noise)


def noisy(Y, z, rng): return Y + z * Y.std(0) * rng.standard_normal(Y.shape)


def ours(a):
    name, z, signal = a; ds = observe(name, noise=z, samples_per_period=100, n_periods=100, seed=3)
    Y = ds.Y if signal == 'full' else embed(ds.Y[:, 0], 3, 12)
    lab, m = measure(Y); return dict(group='ours', case=f'{name} {signal}', added=z, label=lab, **m)


def flow(f, y0, T, dt=.01):
    s = solve_ivp(f, (0, T), y0, t_eval=np.arange(0, T, dt), rtol=1e-8, atol=1e-10); return s.y.T[len(s.t) // 10:]


def negatives():
    rng = np.random.default_rng(7); out = []
    vdp = lambda mu: (lambda t, y: [y[1], mu * (1 - y[0] ** 2) * y[1] - y[0]])
    sl = lambda t, y: [y[0] - 2 * y[1] - (y[0] ** 2 + y[1] ** 2) * y[0], 2 * y[0] + y[1] - (y[0] ** 2 + y[1] ** 2) * y[1], -y[2]]
    cases = {'van der Pol mu 1': flow(vdp(1.), [2, 0], 700), 'van der Pol mu 3': flow(vdp(3.), [2, 0], 900),
             'Stuart-Landau': flow(sl, [1, 0, 1], 400)}
    base = observe(NAMES[0], noise=0., samples_per_period=100, n_periods=100, seed=3).Y
    n = len(base); ramp = np.linspace(-1, 1, n)[:, None]
    for z in (0., .01, .03):
        for k, Y in cases.items(): out.append(('periodic', k, z, noisy(Y, z, rng)))
        out.append(('steady', 'constant', z, np.ones((n, 3)) + max(z, 1e-3) * rng.standard_normal((n, 3))))
        out.append(('trending', f'{NAMES[0]} + ramp 3 std', z, noisy(base + 3 * base.std(0) * ramp, z, rng)))
        out.append(('trending', 'random walk', z, noisy(np.cumsum(rng.standard_normal((n, 3)), 0), z, rng)))
    rows = []
    for g, k, z, Y in out:
        lab, m = measure(Y); rows.append(dict(group=g, case=k, added=z, label=lab, **m))
    return rows


if __name__ == '__main__':
    J = list(itertools.product(NAMES, (0., .01, .03), ('full', 'x embedded')))
    with ProcessPoolExecutor(14) as ex: rows = list(ex.map(ours, J))
    d = pd.DataFrame(rows + negatives()); d.to_csv('../results/not_our_case.csv', index=False)
    for g, q in d.groupby('group'):
        print(f'\n{g}: {len(q)} records; labels {q.label.value_counts().to_dict()}')
        for c in ('noise', 'trend_r2', 'broadband'):
            print(f'   {c:16s} min {q[c].min():.3g}  5% {q[c].quantile(.05):.3g}  median {q[c].median():.3g}  95% {q[c].quantile(.95):.3g}  max {q[c].max():.3g}')
    bad = d[(d.group == 'ours') & (d.label != 'ours')]
    if len(bad): print('\nour-case records labelled otherwise:\n' + bad[['case', 'added', 'label', 'noise', 'trend_r2', 'broadband']].to_string())
