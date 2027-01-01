"""The wild time-scale rule on coarsely sampled records, tested on DEVELOPMENT systems before any wild record is opened.

The Santa Fe laser has about 8 samples per pulsation (published), against 100 per turn on the simulated records. The
rule (bench/FROZEN_METHODS.md): one turn = 2 tau0 measured on the record, resample to 100 samples a turn
(scipy.signal.resample_poly), then run the frozen one-signal pipeline unchanged. Here the instrument samples each
development system at S samples per period (S = 8, 12, 16, and 100 as the reference), the rule is applied, and the
frozen pipeline runs on the resampled first coordinate:
  accuracy: LQN (bench/lqn.py, one-signal settings) found / type right / every eigenvalue within 10 %, scored against
      the truth in physical time (dt of the resampled record);
  wild checks: the share of found true points that pass both checks, and false passes per record (wild_checks.check).
55 3-D development systems, noise 0 / 1 %, 300 periods, seed 3.
-> results/coarse_check.csv, summary .txt.   Run: WORKERS=16 python coarse_check.py [--summary]"""
import os, sys, itertools, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd
from math import gcd
from scipy.signal import resample_poly
from concurrent.futures import ProcessPoolExecutor
from protocol import observe
from estimators.local import embed
from scoring import score_run, share
from embed_rule import tau0
import lqn as LQN
import wild_checks as W
warnings.filterwarnings('ignore')
RATES, NOISE, TARGET = (100, 16, 12, 8), (0., .01), 100
OUT = '../results/coarse_check.csv'


def to_rule(y, dt):
    """The frozen rule: one turn = 2 tau0 samples; resample to TARGET samples a turn. Returns y, dt, tau0, up, down."""
    t0 = tau0(y); up, down = TARGET, 2 * t0; g = gcd(up, down); up, down = up // g, down // g
    return resample_poly(y, up, down), dt * down / up, t0, up, down


def job(a):
    name, z, S = a; out = []
    try:
        ds = observe(name, noise=z, samples_per_period=S, n_periods=300, seed=3)
        y, dt, t0, up, down = to_rule(ds.Y[:, 0], ds.dt)
        info = dict(rate=S, tau0_raw=t0, up=up, down=down, n_raw=len(ds.Y), n_used=len(y))
        # accuracy of the frozen one-signal LQN on the resampled record
        lag = max(1, round(tau0(y) * W.LAG_FRAC)); Y = embed(y, W.M, lag)
        truth = [(np.full(W.M, p['y'][0]), np.array(p['eig'], complex)) for p in ds.fixed_points]
        rows, cnt = score_run(LQN.lqn(Y, dt, W.WINDOW, W.GAP, W.K0, W.STARTS, W.VOTES), truth, Y.std(0))
        acc = {r['point']: r for r in rows}
        for r in W.check(name, z, y, dt, ds.fixed_points):
            r.update(info, false_lqn=cnt['false'])
            if r['kind'] == 'true':
                a_ = acc[r['point']]; r.update(lqn_found=a_['found'], worst=a_['worst'], type_ok=a_['type_ok'])
            out.append(r)
    except Exception as ex: print(name, z, S, 'FAILED', ex, flush=True)
    return out


def summary():
    d = pd.read_csv(OUT); lines = []
    for (z, S), g in d.groupby(['noise', 'rate']):
        tr = g[g.kind == 'true']; f = g[g.kind == 'false']; n_rec = (g.kind == 'record').sum(); fnd = tr[tr.found]
        a, lo, hi = share(tr.lqn_found.astype(bool) & (tr.worst < .1), tr.system)
        lines.append(f'noise {z:.0%}  {S:3d} samples/period  tau0 median {g.tau0_raw.median():5.1f}  '
                     f'LQN found {share(tr.lqn_found.astype(bool), tr.system)[0]:4.0%}  type right '
                     f'{share(tr.lqn_found.astype(bool) & tr.type_ok.astype(bool), tr.system)[0]:4.0%}  '
                     f'all within 10% {a:4.0%} [{lo:.0%}-{hi:.0%}]  | checks: both keep {fnd.both.mean() if len(fnd) else 0:4.0%} '
                     f'of {len(fnd)} found, false passes/record {f.both.sum() / max(n_rec, 1):.2f}')
    txt = '\n'.join(lines); open(OUT.replace('.csv', '.txt'), 'w').write(txt + '\n'); print(txt)


if __name__ == '__main__':
    if '--summary' in sys.argv: summary(); sys.exit()
    names = W.NAMES[:int(os.environ['FIRST'])] if 'FIRST' in os.environ else W.NAMES
    jobs = sorted(itertools.product(names, NOISE, RATES), key=lambda j: -j[2])
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', os.cpu_count()))) as ex:
        d = pd.DataFrame(sum(ex.map(job, jobs), []))
    d.to_csv(OUT, index=False); summary()
