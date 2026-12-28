"""Fig. 3 (Results I, accuracy maps): headline share against (a) how close the data comes (distance to attractor) and
(b) the saddle quantity nu, one small panel per method, pooled over the test sets named on the command line (default held_out).
One line per noise level. Writes fig03a_distance.png and fig03b_nu.png."""
import os, sys, numpy as np, pandas as pd, matplotlib.pyplot as plt
from common import load, add_label, save, good, ROOT, BLUE_SEQ
sets = [a for a in sys.argv[1:] if not a.startswith('-')] or ['held_out']
d = add_label(load('scores.csv')).query('set in @sets')
B = pd.read_csv(os.path.join(ROOT, 'bench/truth/benchmark_set.csv')).rename(columns={'fp': 'point'})
d = d.merge(B[['system', 'point', 'dist', 'nu']], on=['system', 'point'], how='left'); d['g'] = good(d); labs = sorted(d.label.unique())
NC = 5; NR = -(-len(labs) // NC)
for c, name, edges, out in (('dist', 'distance to attractor (std)', [0, .05, .1, .2, .5], 'fig03a_distance.png'),
                            ('nu', r'saddle quantity $\nu$', [0, .25, .5, 1, 10], 'fig03b_nu.png')):
    fig, ax = plt.subplots(NR, NC, figsize=(7.2, 1.75 * NR + .4), sharex=True, sharey=True, constrained_layout=True, squeeze=False)
    for a in ax.flat[len(labs):]: a.set_visible(False)
    for a, m in zip(ax.flat, labs):
        for z in sorted(BLUE_SEQ):
            q = d[(d.label == m) & (d.noise == z)].dropna(subset=[c])
            v = q.groupby(pd.cut(q[c], edges), observed=False).g.mean()
            a.plot(range(len(v)), v.values, '-o', ms=3, color=BLUE_SEQ[z], lw=1.5, label=f'{z:.0%}')
        a.set_title(m, fontsize=7); a.set_ylim(0, 1); a.set_xticks(range(len(edges) - 1), [f'<{e}' for e in edges[1:]], fontsize=6)
        a.yaxis.set_major_formatter(lambda v, _: f'{v:.0%}')
    for a in ax[:, 0]: a.set_ylabel('within 10 %', fontsize=7)
    fig.supxlabel(name, fontsize=8); ax[0, -1].legend(title='noise', fontsize=6, title_fontsize=6); save(fig, out)
