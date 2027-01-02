"""Builds fitted_models.ipynb (cells only; run it with nbconvert --execute). Edit here, not in the notebook."""
import os
import nbformat as nbf
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
C = []
C.append(md(r"""# Fitted models: SINDy, RKNet and the reservoir

Three models are fitted to each record itself, then read for fixed points and eigenvalues: **SINDy**, a sparse polynomial equation; **RKNet**, a network inside a Runge-Kutta step; and the **Kobayashi reservoir**, a learned stand-in read by LQN or SINDy. Each was tuned on a grid on the development systems and frozen.

Everything here is on the **55 development systems** (3-D, 86 fixed points), never the held-out ones; this notebook reads the result tables of the tuning runs. Scoring is the benchmark's own (`bench/scoring.py`): a fixed point counts when it is found and every eigenvalue is within 10 %; ranges resample whole systems.

1. SINDy: a sparse equation fit
2. RKNet: an integrator-embedded network
3. The Kobayashi reservoir, with LQN or SINDy on top
4. All methods side by side

The pretrained forecasters are in `pretrained_models.ipynb`; the method walk-throughs are in `rknet.ipynb` and `kobayashi_reservoir.ipynb`; the frozen settings are in `bench/METHODS.md`."""))
C.append(md(r"""**In short.**
- **The fitted models do well from the full state:** SINDy 59 / 60 % at 0 / 1 % noise, the reservoir's free run read by SINDy 56 / 53 %, RKNet 41 / 39 %, against LQN's 51 / 45 %.
- SINDy works best with a cubic library and a low sparsity threshold; RKNet is steadiest at stride 5.
- The reservoir's own fixed points are wrong, but the data it generates are as good as the record, once it is trained with 1 % input noise."""))
TABLE = '''def table(d, by):
    rows = []
    for k, q in d.groupby(by, sort=False):
        a, lo, hi = share(q.good, q.system); k = k if isinstance(k, tuple) else (k,)
        rows.append(dict(zip(by, k), found=q.found.mean(), type_right=q.type_ok.mean(), within10=a, lo=lo, hi=hi,
                         median_worst=q.worst.median(), false_per_record=q.groupby('system').false.first().mean()))
    return pd.DataFrame(rows)
fmt = lambda x: f'{x:.2f}'
'''
C.append(code(TABLE + r"""import os, sys
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.join('..', 'bench'))
from scoring import share
R = os.path.join('..', 'results')
tune = pd.read_csv(os.path.join(R, 'dynamix_tune.csv'))
fc = pd.read_csv(os.path.join(R, 'dynamix_forecast_check.csv'))
tr = pd.read_csv(os.path.join(R, 'dynamix_trajectory_check.csv'))
pa = pd.read_csv(os.path.join(R, 'panda_trajectory_check.csv'))
si = pd.read_csv(os.path.join(R, 'sindy_tune.csv'))
sf = pd.read_csv(os.path.join(R, 'short_forecast_check.csv'))
rk = pd.read_csv(os.path.join(R, 'rknet_tune.csv'))
rc = pd.read_csv(os.path.join(R, 'reservoir_check.csv'))
rs = pd.read_csv(os.path.join(R, 'restart_check.csv'))
for d in (tune, tr, pa, si, sf, rk, rc, rs): d['good'] = d.found & (d.worst < 0.1)
print(tune.system.nunique(), 'systems;', tune.groupby('system').point.nunique().sum(), 'fixed points;',
      len(tune.groupby(['noise', 'stride', 'context', 'rule', 'thresh'])), 'settings x noise levels')"""))
C.append(md(r"""## 1. SINDy: a sparse equation fit

**SINDy** (Brunton, Proctor & Kutz 2016) fits the velocity as a sparse combination of polynomial terms of the full state (pysindy, STLSQ), so the result is a global ODE; fixed points come from Newton on it and the Jacobian from the fitted equations (`bench/estimators/sindy.py`). Same records as everything else here; the grid is library degree x sparsity threshold (`bench/sindy_tune.py`)."""))
C.append(code(r"""rows = []
for (nz, deg, th), q in si.groupby(['noise', 'degree', 'thresh']):
    a, lo, hi = share(q.good, q.system)
    rows.append(dict(noise=nz, degree=deg, thresh=th, found=q.found.mean(), type_right=q.type_ok.mean(), within10=a, lo=lo, hi=hi,
                     median_worst=q.worst.median(), false_per_record=q.groupby('system').false.first().mean()))
S = pd.DataFrame(rows)
print(S.to_string(index=False, float_format=lambda x: f'{x:.2f}'))
fig, ax = plt.subplots(figsize=(6, 3.4))
for (deg, nz), q in S.groupby(['degree', 'noise']):
    ax.plot(q.thresh, q.within10 * 100, 'o-' if deg == 3 else 's--', label=f'degree {deg}, noise {nz:.0%}')
ax.set_xscale('log'); ax.set_xlabel('STLSQ threshold'); ax.set_ylabel('all eigenvalues within 10 % (%)'); ax.legend(fontsize=7, ncol=2); plt.show()"""))
C.append(md(r"""Cubic beats quadratic at every noise level (the extra terms absorb the non-polynomial parts of some systems), and a low threshold finds more fixed points for a small cost in false ones. Best: **degree 3, threshold 0.01**, frozen (2026-12-28)."""))
C.append(md(r"""## 2. RKNet: an integrator-embedded network

**RKNet**, the integrator-embedded network of Farber, Lapedes, Rico-Martinez & Kevrekidis (1993), learns the vector field with a small network placed inside a Runge-Kutta step, trained on pairs of samples `stride` apart; fixed points by Newton on the network (`bench/rknet_tune.py`). Grid: stride x width x epochs, at three noise levels."""))
C.append(code(r"""K = table(rk, ['noise', 'stride', 'width', 'epochs'])
print(K.to_string(index=False, float_format=fmt))
fig, ax = plt.subplots(figsize=(7, 3.4))
for (st, w, ep), q in K.groupby(['stride', 'width', 'epochs']):
    if ep == 150: ax.plot(q.noise * 100, q.within10 * 100, 'o-', label=f'stride {st}, width {w}')
ax.set_xlabel('noise (%)'); ax.set_ylabel('all eigenvalues within 10 % (%)'); ax.set_title('RKNet, 150 epochs'); ax.legend(fontsize=7); plt.show()"""))
C.append(md(r"""Stride 2 is best on clean data and worst at 3 % noise (it fits the noise); stride 5, width 32, 150 epochs is the steadiest (41 / 39 / 20 %) and is **frozen** (2026-12-28). It sits a little below SINDy and LQN, as expected for a model with no polynomial prior. Tuned on the development systems, like SINDy: the held-out systems are the real test."""))
C.append(md(r"""## 3. The Kobayashi reservoir, with LQN or SINDy on top

An echo-state network after Kobayashi et al. 2021 (N 2000, spectral radius 0.99, leak 0.3, input = state and state 0.15 turn back; input scale picked by forecast valid time on the last 20 % of the record; `bench/estimators/reservoir.py`). Readouts: the reservoir's own fixed points ("exact"), LQN or SINDy on a 300-turn free run, and LQN on 25-sample pieces of the driven reservoir's one-step predictions (`bench/reservoir_check.py`)."""))
C.append(code(r"""print(table(rc, ['noise', 'source']).to_string(index=False, float_format=fmt))
v = rc.drop_duplicates(['system', 'noise'])
print(v.groupby('noise').agg(valid_time=('valid', 'median'), collapsed=('free_std', lambda x: (x < .2).mean())).to_string())"""))
C.append(md(r"""The reservoir's own fixed points are wrong (2-3 %), like DynaMix's slow points, but its **data**, read by LQN or SINDy, matches or beats the true record at 1 % noise (50-52 % against 45 %; the ranges overlap). The free run is much better at 1 % noise than at 0 %, and so is the fit (median valid time 466 against 293 samples): plausibly noise regularizing the training."""))
C.append(md(r"""**Training noise (frozen at 1 %, 2026-12-28).** Adding 1 % Gaussian noise to the reservoir's driving inputs during training only (targets clean) confirms it: on clean records free run SINDy goes from 14 % to 56 % and pieces from 37 % to 48 %; on records that already carry 1 % noise it changes nothing (53 % and 51 %). The table above is the run without training noise; the runs with it follow."""))
C.append(code(r"""for f in ('reservoir_trainnoise.csv', 'reservoir_trainnoise_noisy.csv'):
    d = pd.read_csv(os.path.join(R, f)); d['good'] = d.found & (d.worst < 0.1)
    print(table(d, ['noise', 'train_noise', 'source']).to_string(index=False, float_format=fmt), '\n')"""))
C.append(md(r"""## 4. All methods side by side

Share of fixed points with every eigenvalue within 10 %, with the 90 % range from resampling systems; same 55 development systems, same records."""))
C.append(code(r"""rt = pd.concat([pd.read_csv(os.path.join(R, f)) for f in ('reservoir_trainnoise.csv', 'reservoir_trainnoise_noisy.csv')])
rt['good'] = rt.found & (rt.worst < 0.1)
def line(name, q):
    a, lo, hi = share(q.good, q.system); return dict(method=name, noise=f'{q.noise.iloc[0]:.0%}', within10=a, lo=lo, hi=hi, type_right=q.type_ok.mean())
rows = []
for nz in (0.0, 0.01):
    rows += [line('SINDy, degree 3, threshold 0.01', si[(si.noise == nz) & (si.degree == 3) & (si.thresh == 0.01)]),
             line('LQN on the true record', tr[(tr.noise == nz) & (tr.source == 'true record')]),
             line('LQN on DynaMix forecast', tr[(tr.noise == nz) & (tr.source == 'DynaMix trajectory')]),
             line('DynaMix slow points (stride 4, context 2000, observed, 0.2)', tune[(tune.noise == nz) & (tune.stride == 4) & (tune.context == 2000) & (tune.rule == 'observed') & (tune.thresh == 0.2)]),
             line('LQN on Panda forecast', pa[(pa.noise == nz) & (pa.source == 'Panda trajectory')]),
             line('RKNet, stride 5, width 32, 150 epochs', rk[(rk.noise == nz) & (rk.stride == 5) & (rk.width == 32) & (rk.epochs == 150)]),
             line('Reservoir free run read by SINDy, 1 % training noise', rt[(rt.noise == nz) & (rt.train_noise == 0.01) & (rt.source == 'free run SINDy')])]
T = pd.DataFrame(rows); print(T.to_string(index=False, float_format=lambda x: f'{x:.0%}'))
q = T[T.noise == '0%']
plt.figure(figsize=(7, 3)); y = np.arange(len(q))[::-1]
plt.barh(y, q.within10 * 100, xerr=[(q.within10 - q.lo) * 100, (q.hi - q.within10) * 100], color='C0')
plt.yticks(y, q.method, fontsize=8); plt.xlabel('all eigenvalues within 10 % (%), noise 0 %'); plt.tight_layout(); plt.show()"""))
nb = nbf.v4.new_notebook(cells=C, metadata={'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}})
nbf.write(nb, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fitted_models.ipynb'))
