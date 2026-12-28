"""Fig. 2 (headline): share of true points with every eigenvalue within 10 %, per method, by noise, in each test set.
Dots = share, whiskers = 90 % range from resampling whole systems (scoring.share)."""
import numpy as np, matplotlib.pyplot as plt
from common import load, add_label, save, good, share, BLUE_SEQ, SET_LABEL
d = add_label(load('scores.csv')); sets = [s for s in SET_LABEL if s in set(d.set)]
order = d.assign(g=good(d)).query('set == @sets[0] and noise == 0').groupby('label').g.mean().sort_values().index.tolist()
fig, ax = plt.subplots(1, len(sets), figsize=(2.5 * len(sets) + 1.4, .32 * len(order) + 1), sharey=True, constrained_layout=True)
ax = np.atleast_1d(ax)
for a, s in zip(ax, sets):
    for j, z in enumerate(sorted(BLUE_SEQ)):
        for i, m in enumerate(order):
            q = d[(d.set == s) & (d.noise == z) & (d.label == m)]
            if not len(q): continue
            v, lo, hi = share(good(q), q.system); y = i + (j - 1) * .22
            a.plot([lo, hi], [y, y], color=BLUE_SEQ[z], lw=1.2); a.plot(v, y, 'o', ms=4.5, color=BLUE_SEQ[z], mec='white', mew=.8,
                                                                       label=f'{z:.0%} noise' if i == 0 else None)
    a.set(title=SET_LABEL[s], xlim=(0, 1), xlabel='all eigenvalues within 10 %'); a.xaxis.set_major_formatter(lambda x, _: f'{x:.0%}')
    a.grid(axis='y', visible=False)
ax[0].set_yticks(range(len(order)), order); fig.legend(*ax[0].get_legend_handles_labels(), loc='outside lower center', ncol=3, fontsize=7)
save(fig, 'fig02_headline.png')
