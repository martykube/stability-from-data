"""Probabilities for the expected results that can be calculated: S1, S3 and S5 (results/EXPECTED_RESULTS.md).

Each claim is about scores on systems no choice was tuned on. Treat the 55 development systems (3-D) as a sample from
the same population, and ask how often a new set of systems would make the claim come true: draw a held-out-sized set
of 31 systems (and, for the new-parameter claims, a set of 90) with replacement from the development systems, score
the claim on that set, repeat. The score is the one every method is judged by: the share of fixed points with every
eigenvalue within 10 % (found and worst error below 0.1), pooled over the drawn systems' fixed points.

What this does not capture: the development numbers were used to tune the methods, so held-out scores may come out
lower than any resample of development systems (optimism); and the new-parameter systems are the same systems at
parameters moved by up to 10 %, not new systems. Both make the calculated P an upper end, not a guarantee.

    cd bench && ../.venv/bin/python p_values.py      -> results/p_values.txt
"""
import os
import numpy as np
import pandas as pd

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results')
rng = np.random.default_rng(20270101)
N_DRAWS, N_INNER, N_HELD, N_NEW = 4000, 300, 31, 90


def load(name, **sel):
    d = pd.read_csv(os.path.join(R, name + '.csv'))
    for k, v in sel.items():
        d = d[d[k] == v]
    d = d.copy(); d['good'] = d.found & (d.worst < 0.1)
    return d


# every scored method with per-fixed-point development results, at its frozen setting
METHODS = {
    'LQN (true record)': load('dynamix_trajectory_check', source='true record'),
    'SINDy': load('sindy_tune', degree=3, thresh=0.01),
    'RKNet': load('rknet_tune', stride=5, width=32, epochs=150),
    'reservoir, free run read by SINDy': load('reservoir_check', source='free run SINDy'),
    'reservoir pieces': load('reservoir_check', source='pieces'),
}
PRETRAINED = {
    'DynaMix slow points': load('dynamix_tune', stride=4, context=2000, rule='observed', thresh=0.2),
    'DynaMix forecast': load('dynamix_trajectory_check', source='DynaMix trajectory'),
    'DynaMix short forecasts': load('short_forecast_check', source='dynamix pieces', h=25),
    'Panda forecast': load('panda_trajectory_check', source='Panda trajectory'),
    'Panda short forecasts': load('short_forecast_check', source='panda pieces', h=10),
    'DynaMix restarts': load('restart_check', source='dynamix restarts'),
    'Panda restarts': load('restart_check', source='panda restarts'),
}
NOISES = (0.0, 0.01)                      # the noise levels every method was run at in development


def per_system(d, noise):
    """(good count, point count) per system, aligned on the 55 development systems."""
    q = d[d.noise == noise].groupby('system').good.agg(['sum', 'count'])
    return q.reindex(SYSTEMS).fillna(0).to_numpy()


SYSTEMS = sorted(set(METHODS['LQN (true record)'].system))
T = {(m, n): per_system(d, n) for m, d in {**METHODS, **PRETRAINED}.items() for n in NOISES}


def share(tab, idx):
    g = tab[idx]; return g[..., 0].sum(-1) / np.maximum(g[..., 1].sum(-1), 1)


def draws(n, k=N_DRAWS):
    return rng.integers(0, len(SYSTEMS), size=(k, n))


out = []
def say(s=''):
    print(s); out.append(s)


say(f'{len(SYSTEMS)} development systems; {N_DRAWS} draws of {N_HELD} (held-out size) and {N_NEW} (new-parameter size)')

# S1: LQN's held-out score inside its development 90 % range at both noise levels
ranges = {0.0: (0.41, 0.62), 0.01: (0.34, 0.57)}
H = draws(N_HELD)
ok = np.ones(N_DRAWS, bool)
for n, (lo, hi) in ranges.items():
    s = share(T['LQN (true record)', n], H); ok &= (s >= lo) & (s <= hi)
    say(f'S1  noise {n:.0%}: held-out-sized score inside [{lo:.0%}, {hi:.0%}] in {((s >= lo) & (s <= hi)).mean():.0%} of draws')
say(f'S1  both noise levels: P = {ok.mean():.2f}')

# S3: every pretrained readout at most 15 %, on the held-out and the new-parameter systems
H, N = draws(N_HELD), draws(N_NEW)
ok = np.ones(N_DRAWS, bool)
for (m, n), tab in T.items():
    if m in PRETRAINED:
        worst = np.maximum(share(tab, H), share(tab, N)); ok &= worst <= 0.15
say(f'S3  every pretrained readout <= 15 % on both sets: P = {ok.mean():.2f}')
say('    development scores: ' + ', '.join(f'{m} {share(T[m, n], np.arange(len(SYSTEMS))[None])[0]:.0%} ({n:.0%})'
                                          for m in PRETRAINED for n in NOISES))

# S5: each method's new-parameter score inside its held-out 90 % range (the range by resampling the held-out systems)
def s5(methods):
    H, N = draws(N_HELD, N_DRAWS // 4), draws(N_NEW, N_DRAWS // 4); ok = np.ones(len(H), bool)
    for m in methods:
        for n in NOISES:
            tab = T[m, n]
            inner = H[:, rng.integers(0, N_HELD, size=(N_INNER, N_HELD))]          # resample within each held-out set
            lo, hi = np.percentile(share(tab, inner), [5, 95], axis=1)
            sN = share(tab, N); ok &= (sN >= lo) & (sN <= hi)
    return ok.mean()
say(f'S5  every method with development data, both noise levels: P = {s5(list(METHODS) + list(PRETRAINED)):.2f}')
say(f'S5  one method at a time (LQN, both noise levels): P = {s5(["LQN (true record)"]):.2f}')

open(os.path.join(R, 'p_values.txt'), 'w').write('\n'.join(out) + '\n')
