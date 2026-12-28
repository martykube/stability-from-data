"""Fig. 7 (RQ3, uncertainty): how often each method's nominal 90 % interval covers the true worst eigenvalue, by set and noise,
with the 90 % range from resampling systems. Methods without intervals are left out."""
import numpy as np, matplotlib.pyplot as plt
from common import load, add_label, save, share, BLUE_SEQ, SET_LABEL, INK2
d = add_label(load('scores.csv')).dropna(subset=['covered']); labs = sorted(d.label.unique()); sets = [s for s in SET_LABEL if s in set(d.set)]
fig, ax = plt.subplots(1, len(sets), figsize=(2.3 * len(sets) + 1.2, .35 * len(labs) + 1), sharey=True, constrained_layout=True)
for a, s in zip(np.atleast_1d(ax), sets):
    for j, z in enumerate(sorted(BLUE_SEQ)):
        for i, m in enumerate(labs):
            q = d[(d.set == s) & (d.noise == z) & (d.label == m)]
            if not len(q): continue
            v, lo, hi = share(q.covered.astype(bool), q.system); y = i + (j - 1) * .22
            a.plot([lo, hi], [y, y], color=BLUE_SEQ[z], lw=1.2); a.plot(v, y, 'o', ms=4.5, color=BLUE_SEQ[z], mec='white', label=f'{z:.0%} noise' if i == 0 else None)
    a.axvline(.9, color=INK2, lw=.8, ls='--'); a.set(title=SET_LABEL[s], xlim=(0, 1), xlabel='coverage of 90 % interval')
    a.xaxis.set_major_formatter(lambda v, _: f'{v:.0%}'); a.grid(axis='y', visible=False)
np.atleast_1d(ax)[0].set_yticks(range(len(labs)), labs); fig.legend(*np.atleast_1d(ax)[0].get_legend_handles_labels(), loc='outside lower center', ncol=3, fontsize=7)
save(fig, 'fig07_coverage.png')
