"""Builds models_review.ipynb (cells only; run it with nbconvert --execute). Edit here, not in the notebook."""
import os
import nbformat as nbf
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
C = []
C.append(md(r"""# Pretrained forecasters and SINDy: who finds the fixed points?

**DynaMix** (Hemmer & Durstewitz, NeurIPS 2025) is a pretrained model of dynamical systems: a mixture of almost-linear RNN experts trained on 34 chaotic systems. Given a stretch of a recording as *context*, it forecasts the rest **zero-shot**, with no training on the new system. The question here: does a model that forecasts well also know the system's fixed points and their stability?

We read it two ways (both reported; decided by Marty 2026-12-26):

- **A. Slow points of DynaMix's own map.** DynaMix is a map $z_{t+1} = F(z_t)$ on a 30-dimensional latent state; the first 3 coordinates are the observation. Its fixed points are where $F(z) = z$. It turns out to have none near the system's, only *slow points* where $|F(z) - z|$ is small but not zero (Sussillo & Barak 2013). Linearise there; the eigenvalues $\mu$ of $DF$ give $\lambda = \log\mu / \Delta t$.
- **B. Its trajectory, read by our own method.** Let DynaMix generate 300 turns, then run the same full-state LQN pipeline we use everywhere on that trajectory, and compare with LQN on the true record. This asks only whether DynaMix's *motion* carries the fixed-point structure, whatever is inside the network.

Everything here is on the **55 development systems** (3-D, 86 fixed points), never the held-out ones. The runs were on AWS (`bench/dynamix_tune.py`, `dynamix_forecast_check.py`, `dynamix_trajectory_check.py`); this notebook reads their result tables, so it runs without the model. Scoring is the benchmark's own (`bench/scoring.py`): a fixed point counts when it is found and every eigenvalue is within 10 %; ranges resample whole systems.

1. Readout A: slow points, every setting
2. The control: does DynaMix forecast these systems?
3. Readout B: LQN on DynaMix's trajectory
4. Forecasting well vs knowing the fixed points, system by system
5. Panda, read the same way
6. SINDy: a sparse equation fit
7. All methods side by side
8. Short forecasts, read in pieces
9. RKNet: an integrator-embedded network
10. Kobayashi reservoir, with LQN or SINDy on top
11. Restarts: asking each model for data near the fixed points
12. Decisions for the freeze
13. Which systems the pretrained models have seen"""))
C.append(md(r"""**In short.**
- **Pretrained forecasters carry little stability information.** DynaMix's own slow points: 0 % at every setting. LQN on its 300-turn forecast: 5 %. Panda's long forecast dies out to a near-constant that is not a fixed point: 0 %. Short forecast pieces: 7-13 %; restarts near the candidates: about 9 %.
- **Forecasting well is not knowing the fixed points.** One-turn forecast skill says little about the fixed points; the long-run shape of the attractor says more.
- **The fitted models do well from the full state:** SINDy 59 / 60 % at 0 / 1 % noise, the reservoir's free run read by SINDy 56 / 52 %, RKNet 41 / 39 %, against LQN's 51 / 45 %.
- Of the learned models, only the one trained on the record itself supplies data good enough for LQN."""))
C.append(code(r"""import os, sys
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
C.append(md(r"""## 1. Readout A: slow points, every setting

The adapter has knobs (parameters in `bench/estimators/dynamix.py`, frozen in `bench/METHODS.md` row 10): the **stride** (subsampling before DynaMix sees the record), the **context** length, which 3 of the 30 eigenvalues count (**rule**: the slowest, or the ones whose eigenvectors live most in the observed coordinates), and **how slow counts as fixed** (the residual threshold, as a fraction of the median step). Every combination, at each noise level:"""))
C.append(code(r"""rows = []
for key, q in tune.groupby(['noise', 'stride', 'context', 'rule', 'thresh']):
    a, lo, hi = share(q.good, q.system)
    rows.append(dict(zip(['noise', 'stride', 'context', 'rule', 'thresh'], key), found=q.found.mean(), within10=a, lo=lo, hi=hi,
                     type_ok=q.type_ok.mean(), median_worst=q.worst.median()))
A = pd.DataFrame(rows)
pd.set_option('display.width', 160)
best = A.sort_values(['noise', 'found'], ascending=[True, False]).groupby('noise').head(3)
print('best three settings by "found", each noise level:')
print(best.to_string(index=False, float_format=lambda x: f'{x:.2f}'))
print('\nacross ALL settings and noise levels: max "all within 10%" =', f"{A.within10.max():.0%}", '; max "type right" =', f"{A.type_ok.max():.0%}")"""))
C.append(md(r"""No setting gets a single fixed point fully right, or even its stability type. The knobs barely matter: the two eigenvalue rules give identical scores, and the threshold only trades "found" against false points."""))
C.append(code(r"""fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
for (s, c), q in A[(A.rule == 'observed')].groupby(['stride', 'context']):
    for nz, qq in q.groupby('noise'):
        if nz == 0: ax[0].plot(qq.thresh, qq.found * 100, 'o-', label=f'stride {s}, context {c}')
ax[0].set_xscale('log'); ax[0].set_xlabel('slow-point threshold (x median step)'); ax[0].set_ylabel('fixed points found (%)'); ax[0].legend(fontsize=8); ax[0].set_title('noise 0 %')
same = A.pivot_table(index=['noise', 'stride', 'context', 'thresh'], columns='rule', values='found')
ax[1].plot(same.observed * 100, same.slowest * 100, 'o'); ax[1].plot([0, 20], [0, 20], 'k:', lw=0.8)
ax[1].set_xlabel('found, rule "observed" (%)'); ax[1].set_ylabel('found, rule "slowest" (%)'); ax[1].set_title('the two eigenvalue rules agree')
plt.tight_layout(); plt.show()"""))
C.append(md(r"""## 2. The control: does DynaMix forecast these systems?

Before blaming the readout, check that DynaMix works on these records at all. Same records, context 2000, stride 4. Error in units of the attractor's standard deviation; *persistence* (predict "no change") is the floor any forecaster must beat. Attractor overlap: Hellinger distance between 3-D histograms of the forecast and the truth (0 = identical, 1 = disjoint)."""))
C.append(code(r"""for nz, q in fc.groupby('noise'):
    print(f"noise {nz:.0%}: {len(q)} systems; median error over 1 turn {q.err_1turn.median():.2f} std (persistence {q.persist_1turn.median():.2f}); "
          f"beats persistence over 1 turn in {(q.err_1turn < q.persist_1turn).mean():.0%}; over 5 turns {q.err_5turn.median():.2f} (persistence {q.persist_5turn.median():.2f}); "
          f"Hellinger median {q.hellinger.median():.2f}; blew up {(~q.finite).mean():.0%}")
q = fc[fc.noise == 0]
fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
ax[0].plot(q.persist_1turn, q.err_1turn, 'o', alpha=0.7); ax[0].plot([0, 1.6], [0, 1.6], 'k:', lw=0.8)
ax[0].set_xlabel('persistence error, 1 turn (std)'); ax[0].set_ylabel('DynaMix error, 1 turn (std)'); ax[0].set_title('below the line: DynaMix wins')
ax[1].hist(q.hellinger, bins=20); ax[1].set_xlabel('attractor overlap: Hellinger distance'); ax[1].set_ylabel('systems'); ax[1].set_title('long term: attractor shape')
plt.tight_layout(); plt.show()"""))
C.append(md(r"""DynaMix forecasts these systems well one turn ahead (it beats persistence on most), stays bounded, and partly reproduces the attractors. Over five turns chaos wins, as it must. So the model works; the zero in section 1 is about fixed points, not a broken model."""))
C.append(md(r"""## 3. Readout B: LQN on DynaMix's trajectory

DynaMix generates 300 turns; the full-state LQN pipeline reads fixed points off that, exactly as it would off a measured record. The reference is LQN on the true record at the same sampling and length, so any gap is DynaMix's, not LQN's."""))
C.append(code(r"""rows = []
for (nz, src), q in tr.groupby(['noise', 'source']):
    a, lo, hi = share(q.good, q.system)
    rows.append(dict(noise=f'{nz:.0%}', LQN_on=src, found=f'{q.found.mean():.0%}', type_right=f'{q.type_ok.mean():.0%}',
                     all_within_10=f'{a:.0%} [{lo:.0%}-{hi:.0%}]', median_worst=f'{q.worst.median():.1%}', false_per_record=f"{q.groupby('system').false.first().mean():.1f}"))
print(pd.DataFrame(rows).to_string(index=False))"""))
C.append(md(r"""Read through its motion, DynaMix does carry some stability information: the right type for about a third of the fixed points, where the slow-point readout got none. But its eigenvalues are poor: off by a median of about 21 % against 4–8 % from the true record, and fully within 10 % for only 5 % of points."""))
C.append(code(r"""p = tr[tr.noise == 0].pivot_table(index=['system', 'point'], columns='source', values='worst')
plt.figure(figsize=(5.2, 4.6))
plt.loglog(p['true record'] * 100, p['DynaMix trajectory'] * 100, 'o', alpha=0.6)
lim = [0.1, 1000]; plt.plot(lim, lim, 'k:', lw=0.8); plt.axhline(10, color='r', lw=0.6); plt.axvline(10, color='r', lw=0.6)
plt.xlabel('worst eigenvalue error, LQN on true record (%)'); plt.ylabel('LQN on DynaMix trajectory (%)')
plt.title('each fixed point, noise 0 %  (points missing in either are left out)'); plt.show()"""))
C.append(md(r"""## 4. Forecasting well vs knowing the fixed points, system by system

Do the systems DynaMix forecasts best have the fixed points it gets right? Per system: forecast error one turn ahead, attractor overlap, and the share of its fixed points recovered through readout B."""))
C.append(code(r"""g = tr[(tr.noise == 0) & (tr.source == 'DynaMix trajectory')].groupby('system').agg(typeok=('type_ok', 'mean'), good=('good', 'mean'))
m = fc[fc.noise == 0].set_index('system').join(g, how='inner')
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
ax[0].scatter(m.err_1turn / m.persist_1turn, m.typeok * 100, alpha=0.7)
ax[0].set_xlabel('forecast error / persistence, 1 turn (lower = better forecast)'); ax[0].set_ylabel('fixed points with type right (%)')
ax[1].scatter(m.hellinger, m.typeok * 100, alpha=0.7)
ax[1].set_xlabel('attractor overlap, Hellinger (lower = closer)'); ax[1].set_ylabel('fixed points with type right (%)')
plt.tight_layout(); plt.show()
from scipy.stats import spearmanr
for col in ('err_1turn', 'hellinger'):
    r_, pv = spearmanr(m[col], m.typeok)
    print(f'Spearman, {col} vs type right: {r_:+.2f} (p = {pv:.2f}, {len(m)} systems)')"""))
C.append(md(r"""One-turn forecast skill says little about the fixed points (weak, not significant). Attractor shape says more: systems whose long-run attractor DynaMix reproduces more closely are the ones where it gets more stability types right. So "moves like the system" is not one thing: short-term prediction can be good while the fixed-point structure is wrong, and it is the long-run geometry that goes with the fixed points."""))
C.append(md(r"""**Candidate headline for the pretrained part of the paper:** a pretrained forecaster reproduces the motion well and the fixed-point structure only partly; how much you recover depends on how you read it (none from its own slow points, some through its trajectory). One model, one family of readouts, development systems only, so this is a claim about DynaMix, not about all pretrained models."""))
C.append(md(r"""## 5. Panda, read the same way

**Panda** (Patched Attention for Nonlinear Dynamics; Lai, Bao & Gilpin, ICLR 2026; weights `GilpinLab/panda-72M`) is a transformer forecaster pretrained on about 20,000 synthetic chaotic systems. It has no state-to-state map to linearise, so only readout B applies: Panda forecasts 300 turns from a 512-point context (its maximum), and LQN reads that. The records are written by the main environment and only forecast in Panda's own (`bench/panda_trajectory_check.py`), so the "true record" rows are identical to section 3's."""))
C.append(code(r"""rows = []
for (nz, src), q in pa.groupby(['noise', 'source']):
    a, lo, hi = share(q.good, q.system)
    rows.append(dict(noise=f'{nz:.0%}', LQN_on=src, found=f'{q.found.mean():.0%}', type_right=f'{q.type_ok.mean():.0%}',
                     all_within_10=f'{a:.0%} [{lo:.0%}-{hi:.0%}]', median_worst=f'{q.worst.median():.1%}'))
print(pd.DataFrame(rows).to_string(index=False))
cache = os.path.join(R, 'panda_cache')
if os.path.isdir(cache):   # forecasts are not in git; this part runs where they were made
    import glob
    e1, p1, sr, gap = [], [], [], []
    for f in sorted(glob.glob(os.path.join(cache, '*_0.0.npz'))):
        r = np.load(f); P = np.load(f.replace('.npz', '.panda.npy')); sd = r['sd']
        e1.append(np.sqrt((((P[:25] - r['ref'][:25]) / sd)**2).mean())); p1.append(np.sqrt((((r['ctx'][-1] - r['ref'][:25]) / sd)**2).mean()))
        sr.append((P[-2500:].std(0) / sd).min())
        if len(r['ty']): gap.append(np.min(np.linalg.norm((r['ty'] - P[-1]) / sd, axis=1)))
    e1, p1, sr, gap = map(np.array, (e1, p1, sr, gap))
    print(f'\none turn ahead: median error {np.median(e1):.2f} std (persistence {np.median(p1):.2f}); beats persistence on {(e1 < p1).mean():.0%}')
    print(f'last 100 turns: forecast std / true std median {np.median(sr):.2f}; collapsed (< 0.2) on {(sr < .2).mean():.0%} of systems')
    print(f'where it ends: median {np.median(gap):.2f} std from the nearest true fixed point; within the scoring radius 0.2 on {(gap < .2).mean():.0%}')
    i = int(np.argsort(sr)[len(sr) // 2]); f = sorted(glob.glob(os.path.join(cache, '*_0.0.npz')))[i]
    r = np.load(f); P = np.load(f.replace('.npz', '.panda.npy'))
    plt.figure(figsize=(11, 2.8)); plt.plot(r['ref'][:, 0], lw=0.6, label='true'); plt.plot(P[:, 0], lw=0.6, label='Panda forecast')
    plt.title(os.path.basename(f).split('_')[0] + ': first coordinate, 300 turns (a typical system)'); plt.xlabel('sample (25 a turn)'); plt.legend(); plt.show()
else: print('(Panda forecasts not present here; the summary above is from results/panda_trajectory_check.csv)')"""))
C.append(md(r"""Panda is the better short-term forecaster of the two (median one-turn error about 0.10 std against DynaMix's 0.27), but its long forecasts die out: on most systems the motion decays to almost a constant, mostly **not** at a true fixed point. LQN can read nothing off a trajectory that has stopped moving. Caveat for the paper: Panda is built for short horizons, and 300 turns is far outside them; the test is fair for "does its dynamics carry the structure", not for "is Panda a good forecaster"."""))
C.append(md(r"""## 6. SINDy: a sparse equation fit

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
C.append(md(r"""Cubic beats quadratic at every noise level (the extra terms absorb the non-polynomial parts of some systems), and a low threshold finds more fixed points for a small cost in false ones. Best: **degree 3, threshold 0.01**, frozen (Marty, 2026-12-28)."""))
C.append(md(r"""## 7. All methods side by side

Share of fixed points with every eigenvalue within 10 %, with the 90 % range from resampling systems; same 55 development systems, same records."""))
C.append(code(r"""def line(name, q):
    a, lo, hi = share(q.good, q.system); return dict(method=name, noise=f'{q.noise.iloc[0]:.0%}', within10=a, lo=lo, hi=hi, type_right=q.type_ok.mean())
rows = []
for nz in (0.0, 0.01):
    rows += [line('SINDy, degree 3, threshold 0.01', si[(si.noise == nz) & (si.degree == 3) & (si.thresh == 0.01)]),
             line('LQN on the true record', tr[(tr.noise == nz) & (tr.source == 'true record')]),
             line('LQN on DynaMix forecast', tr[(tr.noise == nz) & (tr.source == 'DynaMix trajectory')]),
             line('DynaMix slow points (stride 4, context 2000, observed, 0.2)', tune[(tune.noise == nz) & (tune.stride == 4) & (tune.context == 2000) & (tune.rule == 'observed') & (tune.thresh == 0.2)]),
             line('LQN on Panda forecast', pa[(pa.noise == nz) & (pa.source == 'Panda trajectory')])]
T = pd.DataFrame(rows); print(T.to_string(index=False, float_format=lambda x: f'{x:.0%}'))
q = T[T.noise == '0%']
plt.figure(figsize=(7, 3)); y = np.arange(len(q))[::-1]
plt.barh(y, q.within10 * 100, xerr=[(q.within10 - q.lo) * 100, (q.hi - q.within10) * 100], color='C0')
plt.yticks(y, q.method, fontsize=8); plt.xlabel('all eigenvalues within 10 % (%), noise 0 %'); plt.tight_layout(); plt.show()"""))
TABLE = '''def table(d, by):
    rows = []
    for k, q in d.groupby(by, sort=False):
        a, lo, hi = share(q.good, q.system); k = k if isinstance(k, tuple) else (k,)
        rows.append(dict(zip(by, k), found=q.found.mean(), type_right=q.type_ok.mean(), within10=a, lo=lo, hi=hi,
                         median_worst=q.worst.median(), false_per_record=q.groupby('system').false.first().mean()))
    return pd.DataFrame(rows)
fmt = lambda x: f'{x:.2f}'
'''
C.append(md(r"""## 8. Short forecasts, read in pieces

A pretrained model forecasts best over a short horizon, so instead of one long forecast we start it at many places in the record, keep only the first `h` samples of each forecast, and run LQN with derivatives taken inside each piece only (`bench/short_forecast_check.py`). The control is the true record cut into the same pieces."""))
C.append(code(TABLE + r"""print(table(sf, ['noise', 'source', 'h']).to_string(index=False, float_format=fmt))"""))
C.append(md(r"""Cutting the true record into pieces costs nothing (about 53 % against 51 % whole), so the method is sound; the models' pieces score 7-13 %. Their forecasts are good step by step, but not in the derivatives LQN needs near a fixed point."""))
C.append(md(r"""## 9. RKNet: an integrator-embedded network

**RKNet**, the integrator-embedded network of Farber, Lapedes, Rico-Martinez & Kevrekidis (1993), learns the vector field with a small network placed inside a Runge-Kutta step, trained on pairs of samples `stride` apart; fixed points by Newton on the network (`bench/rknet_tune.py`). Grid: stride x width x epochs, at three noise levels."""))
C.append(code(r"""K = table(rk, ['noise', 'stride', 'width', 'epochs'])
print(K.to_string(index=False, float_format=fmt))
fig, ax = plt.subplots(figsize=(7, 3.4))
for (st, w, ep), q in K.groupby(['stride', 'width', 'epochs']):
    if ep == 150: ax.plot(q.noise * 100, q.within10 * 100, 'o-', label=f'stride {st}, width {w}')
ax.set_xlabel('noise (%)'); ax.set_ylabel('all eigenvalues within 10 % (%)'); ax.set_title('RKNet, 150 epochs'); ax.legend(fontsize=7); plt.show()"""))
C.append(md(r"""Stride 2 is best on clean data and worst at 3 % noise (it fits the noise); stride 5, width 32, 150 epochs is the steadiest (41 / 39 / 20 %) and is **frozen** (Marty, 2026-12-28). It sits a little below SINDy and LQN, as expected for a model with no polynomial prior. Tuned on the development systems, like SINDy: the held-out systems are the honest test."""))
C.append(md(r"""## 10. Kobayashi reservoir, with LQN or SINDy on top

An echo-state network after Kobayashi et al. 2021 (N 2000, spectral radius 0.99, leak 0.3, input = state and state 0.15 turn back; input scale picked by forecast valid time on the last 20 % of the record; `bench/estimators/reservoir.py`). Readouts: the reservoir's own fixed points ("exact"), LQN or SINDy on a 300-turn free run, and LQN on 25-sample pieces of the driven reservoir's one-step predictions (`bench/reservoir_check.py`)."""))
C.append(code(r"""print(table(rc, ['noise', 'source']).to_string(index=False, float_format=fmt))
v = rc.drop_duplicates(['system', 'noise'])
print(v.groupby('noise').agg(valid_time=('valid', 'median'), collapsed=('free_std', lambda x: (x < .2).mean())).to_string())"""))
C.append(md(r"""The reservoir's own fixed points are wrong (2-3 %), like DynaMix's slow points, but its **data**, read by LQN or SINDy, matches or beats the true record at 1 % noise (50-52 % against 45 %; the ranges overlap). The free run is much better at 1 % noise than at 0 %, and so is the fit (median valid time 466 against 293 samples): plausibly noise regularizing the training."""))
C.append(md(r"""**Training noise (frozen at 1 %, Marty, 2026-12-28).** Adding 1 % Gaussian noise to the reservoir's driving inputs during training only (targets clean) confirms it: on clean records free run SINDy goes from 14 % to 56 % and pieces from 37 % to 48 %; on records that already carry 1 % noise it changes nothing (53 % and 51 %). The table above is the run without training noise; the runs with it follow."""))
C.append(code(r"""for f in ('reservoir_trainnoise.csv', 'reservoir_trainnoise_noisy.csv'):
    d = pd.read_csv(os.path.join(R, f)); d['good'] = d.found & (d.worst < 0.1)
    print(table(d, ['noise', 'train_noise', 'source']).to_string(index=False, float_format=fmt), '\n')"""))
C.append(md(r"""## 11. Restarts: asking each model for data near the fixed points

LQN needs data close to the fixed point. For each candidate the patch detector finds in the true record, take the closest passes (up to 60), start each model 12 samples before the closest approach and keep a 25-sample piece; LQN reads only those pieces (`bench/restart_check.py`). "True restarts" uses the true record's own pieces: the ceiling for the idea."""))
C.append(code(r"""X = table(rs, ['noise', 'source'])
print(X.to_string(index=False, float_format=fmt))
q = X[X.noise == 0.01]; y = np.arange(len(q))[::-1]
plt.figure(figsize=(7, 2.8)); plt.barh(y, q.within10 * 100, xerr=[(q.within10 - q.lo) * 100, (q.hi - q.within10) * 100])
plt.yticks(y, q.source); plt.xlabel('all eigenvalues within 10 % (%), noise 1 %'); plt.tight_layout(); plt.show()"""))
C.append(md(r"""Restarting near the candidates helps a little on the true record (56 / 49 % against 51 / 45 %). The reservoir's restarts (frozen recipe, with 1 % training noise; rerun 2026-12-28) match the true record at both noise levels (51 / 50 %); DynaMix's and Panda's stay near 9 %. The run without training noise is kept as `results/restart_check_tn0.csv` (36 / 51 %). Of the learned models, only the one trained on the record itself supplies data good enough for LQN."""))
C.append(md(r"""## 12. Decisions made for the freeze

| # | Decision | Options | Chosen |
|---|---|---|---|
| 1 | Readouts reported | slow points, trajectory + LQN | **both** (decided 2026-12-26) |
| 2 | Slow-point threshold | 0.05, 0.1, 0.2, 0.5 × median step | 0.2: finds the most at the lowest false-point rate; nothing scores at any value |
| 3 | Eigenvalue rule | slowest, observed | observed (identical scores; it is the one that means "the eigenvalues you'd see in the data") |
| 4 | Gate noise | off (deterministic), averaged | off: reproducible, and the published forecaster's default for evaluation |
| 5 | Stride, context | 1 or 4; 512 or 2000 | stride 4, context 2000: best on both readouts and the forecast check used it |
| 6 | Panda | add, leave out | **added** (Marty, 2026-12-28), read through LQN on its forecast (section 5) |
| 7 | SINDy library and threshold | degree 2 or 3; 0.01-0.2 | **frozen: degree 3, threshold 0.01** (Marty, 2026-12-28) |
| 8 | Short-forecast piece length | 10 or 25 samples | proposed: 25 for DynaMix, 10 for Panda (to discuss) |
| 9 | RKNet stride, width, epochs | 2/5/10; 16/32; 60/150 | **frozen: stride 5, width 32, 150 epochs** (Marty, 2026-12-28) |
| 10 | Reservoir readouts | exact, free run LQN, free run SINDy, pieces | **frozen: pieces and free run SINDy** (Marty, 2026-12-28); exact reported as a negative result |
| 11 | Restart readout | report, leave out | proposed: report true, DynaMix, Panda and reservoir restarts (to discuss) |

DynaMix settings 2–5 barely move the result, so freezing them is bookkeeping: the point is that they are fixed **before** the held-out systems and the boards are opened."""))
C.append(md(r"""## 13. Which systems the pretrained models have seen (`notes/pretrained-corpus.md`)

Scores on a system the model trained on mean less than scores on one it never saw. DynaMix trained on 34 systems whose names appear only in a figure in its paper (gap: transcribe Fig. 10); its paper's 54-system **test** list includes Lorenz and a jerk circuit, so both are out of its training corpus. **Panda** (Lai, Bao & Gilpin, ICLR 2026) is a second pretrained model, a transformer trained on about 20,000 synthetic systems built by coupling pairs of 129 known chaotic systems; it held out 20 of those 129, but never names them, so for any of our systems "unseen by Panda" can't be checked. SINDy trains on nothing but the record, so it has no corpus question. Paper 1 labels each system in-corpus, unseen parameters, out-of-corpus, or **unknown**, and does not guess."""))
nb = nbf.v4.new_notebook(cells=C, metadata={'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}})
nbf.write(nb, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models_review.ipynb'))
