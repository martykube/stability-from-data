"""Control for the DynaMix grid: does DynaMix FORECAST the development systems well, on the same records? If it does,
the gap between forecasting and fixed-point stability is the finding; if not, the stability failure is mundane.
55 3-D development systems, noise 0 / 1 %, 300 turns, 100 samples per period, seed 3, stride 4 (25 samples a turn),
context 2000, the published forecaster (pos_embedding, standardize). Measures, as in Hemmer & Durstewitz 2025:
  short term: error over the first turn (25 steps) and 5 turns, RMS over coordinates, in units of the data's std;
  long term: attractor overlap, Hellinger distance between 3-D occupation histograms (10 bins a side, std units) of a
  2000-step free forecast and the true continuation (0 = same, 1 = disjoint).
Baseline for the short-term error: persistence (last context point repeated).
-> results/dynamix_forecast_check.csv, summary .txt"""
import os, sys, csv, warnings, itertools
import pinned
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pandas as pd, torch
from concurrent.futures import ProcessPoolExecutor
from protocol import observe, held_out
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.expanduser('~/ext/DynaMix-python/src'))
B = list(csv.DictReader(open('truth/benchmark_set.csv'))); NAMES = sorted({r['system'] for r in B if r['dim'] == '3'} - held_out())
OUT = '../results/dynamix_forecast_check.csv'; STRIDE, CTX, H = 4, 2000, 2000


def hellinger(A, Bm, lo, hi, bins=10):
    edges = [np.linspace(lo[k], hi[k], bins + 1) for k in range(3)]
    p = np.histogramdd(A, edges)[0].ravel(); q = np.histogramdd(Bm, edges)[0].ravel()
    p, q = p / max(p.sum(), 1), q / max(q.sum(), 1)
    return float(np.sqrt(max(0., 1 - np.sum(np.sqrt(p * q)))))


def job(a):
    name, z = a
    try:
        torch.set_num_threads(1)
        from dynamix.utilities.utilities import load_hf_model
        from dynamix.model.forecaster import DynaMixForecaster
        ds = observe(name, noise=z, samples_per_period=100, n_periods=300, seed=3); Y = ds.Y[::STRIDE]
        if len(Y) < CTX + H: return []
        ctx, fut = Y[-(CTX + H):-H], Y[-H:]
        f = DynaMixForecaster(pinned.dynamix())
        torch.manual_seed(pinned.SEED); P = np.asarray(f.forecast(torch.tensor(ctx, dtype=torch.float32), H, preprocessing_method='pos_embedding', standardize=True))
        s = Y.std(0); e = np.sqrt((((P - fut) / s) ** 2).mean(1)); pe = np.sqrt((((ctx[-1] - fut) / s) ** 2).mean(1))
        lo, hi = Y.min(0), Y.max(0); finite = bool(np.isfinite(P).all())
        return [dict(system=name, noise=z, err_1turn=float(e[:25].mean()), err_5turn=float(e[:125].mean()),
                     persist_1turn=float(pe[:25].mean()), persist_5turn=float(pe[:125].mean()),
                     hellinger=hellinger(P, fut, lo, hi) if finite else 1.0, finite=finite)]
    except Exception as ex: print(name, z, 'FAILED', ex, flush=True); return []


def summary():
    d = pd.read_csv(OUT); lines = []
    for z, g in d.groupby('noise'):
        lines.append(f'noise {z:.0%}: {len(g)} systems; median error over 1 turn {g.err_1turn.median():.2f} std (persistence {g.persist_1turn.median():.2f}), '
                     f'over 5 turns {g.err_5turn.median():.2f} (persistence {g.persist_5turn.median():.2f}); beats persistence over 1 turn in '
                     f'{(g.err_1turn < g.persist_1turn).mean():.0%}; attractor overlap Hellinger median {g.hellinger.median():.2f}, '
                     f'< 0.3 in {(g.hellinger < .3).mean():.0%}; blew up {(~g.finite).mean():.0%}')
    txt = '\n'.join(lines); open(OUT.replace('.csv', '.txt'), 'w').write(txt + '\n'); print(txt)


if __name__ == '__main__':
    if '--summary' in sys.argv: summary(); sys.exit()
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', os.cpu_count()))) as ex: d = pd.DataFrame(sum(ex.map(job, list(itertools.product(NAMES, (0., .01)))), []))
    d.to_csv(OUT, index=False); summary()
