"""Development / held-out split, BY SYSTEM, made 2026-12-15 before the smoothing window or any denoising step was tuned.
All 90 systems had already been used in sweeps 1-3 and the predictor, so 'test' is held out from now on, not unseen.
Systems studied one at a time stay in dev. Stratified by vector-field class; fixed seed; never regenerate."""
import os, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, 'split.csv')
assert not os.path.exists(OUT), 'split already fixed; do not regenerate'
DEV = {'Lorenz', 'Rossler', 'Chua', 'Rucklidge'}
c = pd.read_csv(os.path.join(H, '..', '..', 'results', 'system-class.csv')); rng = np.random.default_rng(20261215); test = set()
for k, g in c.groupby('cls'):
    pool = sorted(set(g.system) - DEV); test |= set(rng.choice(pool, round(len(g) / 3), replace=False))
c['split'] = np.where(c.system.isin(test), 'test', 'dev'); c.to_csv(OUT, index=False)
