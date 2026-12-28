"""Fig. 4 (Results I, the biased eigenvalue): signed relative error of the real eigenvalue, Re and Im of the complex pair,
saddle-foci found, per method, test set held_out (or the set named on the command line). Box = middle half, line = median."""
import sys, numpy as np, matplotlib.pyplot as plt
from common import load, add_label, save, CAT, INK2
s = ([a for a in sys.argv[1:] if not a.startswith('-')] or ['held_out'])[0]
d = add_label(load('scores.csv')).query('set == @s'); labs = sorted(d.label.unique()); Q = [('err_real', r'$\lambda_r$'), ('err_cre', r'Re $\lambda_c$'), ('err_cim', r'Im $\lambda_c$')]
fig, ax = plt.subplots(1, 3, figsize=(7.2, .3 * len(labs) + 1.2), sharey=True, sharex=True, constrained_layout=True)
for a, z in zip(ax, (0., .01, .03)):
    for j, (c, name) in enumerate(Q):
        x = [d[(d.label == m) & (d.noise == z)][c].dropna().values for m in labs]
        a.boxplot(x, positions=np.arange(len(labs)) + (j - 1) * .26, widths=.22, orientation='horizontal', showfliers=False, patch_artist=True,
                  boxprops=dict(facecolor=CAT[j], edgecolor=CAT[j]), medianprops=dict(color='white', lw=1.5),
                  whiskerprops=dict(color=CAT[j]), capprops=dict(color=CAT[j]))
        a.plot([], [], 's', color=CAT[j], label=name)
    a.axvline(0, color=INK2, lw=.8); a.set(title=f'{z:.0%} noise', xlabel='signed relative error'); a.grid(axis='y', visible=False)
    a.set_xlim(-1, 1); a.xaxis.set_major_formatter(lambda v, _: f'{v:.0%}')
fig.text(1, 0, 'axis clipped at ±100 %', ha='right', va='bottom', fontsize=6, color=INK2); ax[0].set_yticks(range(len(labs)), labs); ax[-1].legend(fontsize=7, loc='lower right'); save(fig, 'fig04_biased_eigenvalue.png')
