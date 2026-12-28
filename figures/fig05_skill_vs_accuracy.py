"""Fig. 5 (Results II): forecast skill against fixed-point accuracy for the learned models. One dot per (system, noise, seed):
x = one-turn forecast error, y = median worst eigenvalue error over the system's found points. Spearman rho in each title."""
import sys, numpy as np, matplotlib.pyplot as plt
from scipy.stats import spearmanr
from common import load, save, BLUE_SEQ, METHOD_LABEL
s = ([a for a in sys.argv[1:] if not a.startswith('-')] or ['held_out'])[0]
f = load('forecast.csv').query('set == @s'); d = load('scores.csv').query('set == @s')
d = d[d.readout.isin(['-', 'slow_point']) | d.readout.isna()]
w = d.groupby(['method', 'system', 'noise', 'seed']).worst.median().reset_index(); j = f.merge(w, on=['method', 'system', 'noise', 'seed'])
ms = sorted(j.method.unique()); fig, ax = plt.subplots(1, len(ms), figsize=(2.4 * len(ms), 2.4), sharey=True, constrained_layout=True, squeeze=False)
for a, m in zip(ax[0], ms):
    q = j[j.method == m].dropna(subset=['worst'])
    for z in sorted(BLUE_SEQ):
        r = q[q.noise == z]; a.scatter(r.forecast_err, r.worst, s=14, color=BLUE_SEQ[z], ec='white', lw=.5, label=f'{z:.0%}')
    rho = spearmanr(q.forecast_err, q.worst).statistic if len(q) > 2 else np.nan
    a.set(xscale='log', yscale='log', title=f'{METHOD_LABEL.get(m, m)}  ' + r'$\rho$' + f' = {rho:.2f}', xlabel='forecast error (std)')
from matplotlib.ticker import NullFormatter
for a in ax[0]: a.xaxis.set_minor_formatter(NullFormatter())
ax[0, 0].set_ylabel('median worst eigenvalue error'); ax[0, 0].legend(title='noise', fontsize=6, title_fontsize=6)
save(fig, 'fig05_skill_vs_accuracy.png')
