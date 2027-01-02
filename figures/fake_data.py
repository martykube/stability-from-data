"""Write a SYNTHETIC copy of every figure input to figures/fake/ so the figure scripts can be tested before the real runs.
Nothing here is a result: the numbers are random draws shaped only so every panel has something to show."""
import os, numpy as np, pandas as pd
from common import HERE, ROOT
rng = np.random.default_rng(20261226); OUT = os.path.join(HERE, 'fake'); os.makedirs(OUT, exist_ok=True)
B = pd.read_csv(os.path.join(ROOT, 'bench/truth/benchmark_set.csv')); S = pd.read_csv(os.path.join(ROOT, 'bench/truth/split.csv'))
split = dict(zip(S.system, S.split))
M = [('affine', '-', .3), ('lqn', '-', .7), ('so', '-', .35), ('upo', '-', .3), ('cubic', '-', .4), ('kobayashi', '-', .35),
     ('rknet', '-', .45), ('dynamix', 'slow_point', .05), ('dynamix', 'trajectory', .1)]
rows, fc = [], []
for set_ in ('development', 'held_out', 'fresh_params'):
    for (m, ro, skill) in M:
        for z in (0., .01, .03):
            for seed in (1, 2):
                for sysname, g in B.groupby('system'):
                    if (split.get(sysname) == 'dev') != (set_ == 'development'): continue
                    false = rng.poisson(.3 + 3 * z * 10 * (1 - skill)); scale = .02 / skill * (1 + 30 * z)
                    for _, p in g.iterrows():
                        found = rng.random() < .5 + .45 * skill; sf = p.kind == 'saddle-focus'
                        w = rng.lognormal(np.log(scale * (1 + p.dist * 5)), .9) if found else np.nan
                        rows.append(dict(method=m, readout=ro, set=set_, system=sysname, noise=z, seed=seed, point=p.fp, found=found,
                                         loc=rng.exponential(.03) if found else np.nan, worst=w, growth=w * rng.random() if found else np.nan,
                                         type_ok=found and rng.random() < .6 + .4 * skill,
                                         err_real=rng.normal(-1.5 * scale, scale) if found and sf else np.nan,
                                         err_cre=rng.normal(-.5 * scale, scale) if found and sf else np.nan,
                                         err_cim=rng.normal(0, .5 * scale) if found and sf else np.nan, false=false,
                                         covered=(rng.random() < .8) if found and m in ('lqn', 'rknet', 'kobayashi') else np.nan,
                                         seconds=rng.lognormal(3, 1)))
                    if m in ('kobayashi', 'rknet', 'dynamix') and ro != 'trajectory':
                        fc.append(dict(method=m, set=set_, system=sysname, noise=z, seed=seed, forecast_err=rng.lognormal(np.log(.3 + z * 5), .5)))
pd.DataFrame(rows).to_csv(os.path.join(OUT, 'scores.csv'), index=False); pd.DataFrame(fc).to_csv(os.path.join(OUT, 'forecast.csv'), index=False)
# circuit: 8 settings of A, 5 boards, truth from the jerk polynomial at x* = -1: l^3 + A l^2 + l + 1 = 0
A = np.linspace(.571, .833, 8); tr, ci = [], []
for b in range(1, 6):
    for s, a in enumerate(A, 1):
        r = np.roots([1, a, 1, 1]); c = r[np.argmax(abs(r.imag))]; q = dict(lam_r=r[np.argmin(abs(r.imag))].real, re_c=c.real, im_c=abs(c.imag))
        for k, v in q.items():
            tr.append(dict(board=b, setting=s, quantity=k, truth=v, lo=v - .007 * abs(v) - .002, hi=v + .007 * abs(v) + .002))
            for m, sd in (('lqn', .03), ('so', .08), ('rknet', .05)):
                for run in range(1, 6):
                    e = v + rng.normal(0, sd * (abs(v) + .1)); ci.append(dict(method=m, board=b, setting=s, run=run, quantity=k, estimate=e,
                                                                             lo=e - 1.6 * sd * (abs(v) + .1), hi=e + 1.6 * sd * (abs(v) + .1)))
pd.DataFrame(tr).to_csv(os.path.join(OUT, 'circuit_truth.csv'), index=False); pd.DataFrame(ci).to_csv(os.path.join(OUT, 'circuit.csv'), index=False)
W = [(d, f'{p}{i}') for d, p, n in (('laser', 'L', 5), ('ecg', 'E', 3), ('enso', 'N', 2), ('sunspots', 'SN', 3), ('central-park', 'CP', 2), ('treasury', 'T', 2), ('bonn', 'BA', 1), ('bonn', 'BE', 3)) for i in range(1, n + 1)]
pd.DataFrame([dict(dataset=d, claim=c, prediction='(see results/EXPECTED_RESULTS.md)', outcome=rng.choice(['pass', 'fail', 'no call']),
                   note='fake') for d, c in W]).to_csv(os.path.join(OUT, 'wild.csv'), index=False)
open(os.path.join(OUT, 'FAKE'), 'w').write('Synthetic data from figures/fake_data.py. Not results.\n'); print('wrote', OUT)
