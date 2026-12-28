"""Fig. 6 (precision): per method, (a) the share of true points found and (b) false fixed points per record, by noise level,
held_out set (or the set named). Whiskers = 90 % range from resampling whole systems."""
import sys, numpy as np, matplotlib.pyplot as plt
from common import load, add_label, save, share, BLUE_SEQ
s = ([a for a in sys.argv[1:] if not a.startswith('-')] or ['held_out'])[0]
d = add_label(load('scores.csv')).query('set == @s')
rec = d.groupby(['label', 'noise', 'system', 'seed']).agg(false=('false', 'first')).reset_index()
order = d.query('noise == 0').groupby('label').found.mean().sort_values().index.tolist()
rng = np.random.default_rng(0)
def mean_ci(x, sysn, n=2000):
    u = np.unique(sysn); m = np.array([x[sysn == q].mean() for q in u]); i = rng.integers(len(u), size=(n, len(u)))
    return x.mean(), *np.percentile(m[i].mean(1), [5, 95])
fig, ax = plt.subplots(1, 2, figsize=(6.4, .32 * len(order) + 1), sharey=True, constrained_layout=True)
for j, z in enumerate(sorted(BLUE_SEQ)):
    for i, m in enumerate(order):
        y = i + (j - 1) * .22; q = d[(d.label == m) & (d.noise == z)]; r = rec[(rec.label == m) & (rec.noise == z)]
        if not len(q): continue
        for a, (v, lo, hi) in zip(ax, (share(q.found.astype(bool), q.system), mean_ci(r.false.values.astype(float), r.system.values))):
            a.plot([lo, hi], [y, y], color=BLUE_SEQ[z], lw=1.2); a.plot(v, y, 'o', ms=4.5, color=BLUE_SEQ[z], mec='white', label=f'{z:.0%} noise' if i == 0 else None)
ax[0].set(xlim=(0, 1), xlabel='true points found', title='(a) found'); ax[0].xaxis.set_major_formatter(lambda v, _: f'{v:.0%}')
ax[1].set(xlabel='false fixed points per record', title='(b) false'); ax[1].set_xlim(left=0)
for a in ax: a.grid(axis='y', visible=False)
ax[0].set_yticks(range(len(order)), order); fig.legend(*ax[0].get_legend_handles_labels(), loc='outside lower center', ncol=3, fontsize=7); save(fig, 'fig06_precision.png')
