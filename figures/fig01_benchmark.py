"""Fig. 1 (paper section 4.1): the benchmark. (a) fixed points per dysts flow, (b) distance from each benchmark point to the attractor,
(c) the saddle quantity nu of the saddle-foci. Uses the truth tables only, so it is drawn from real data already."""
import os, json, numpy as np, pandas as pd, matplotlib.pyplot as plt
from common import ROOT, save, CAT, INK2
D = json.load(open(os.path.join(ROOT, 'bench/truth/dysts_fixed_points.json')))
n = np.array([d['n_fixed_points'] for d in D if d.get('n_fixed_points') is not None])
B = pd.read_csv(os.path.join(ROOT, 'bench/truth/benchmark_set.csv'))
fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.3), constrained_layout=True)
bins = np.r_[-.5, .5, 1.5, 2.5, 3.5, 4.5, 6.5, 8.5, 16.5, 32.5, 64.5, 256.5]
h, _ = np.histogram(n, bins); lab = ['0', '1', '2', '3', '4', '5-6', '7-8', '9-16', '17-32', '33-64', '>64']
ax[0].bar(range(len(h)), h, color=CAT[0], width=.8); ax[0].set_xticks(range(len(h)), lab, rotation=60)
ax[0].set(xlabel='fixed points per flow', ylabel='flows', title=f'(a) {len(n)} flows', ); ax[0].grid(axis='x', visible=False)
G = [(k, g.dist.values) for k, g in B.groupby('kind')]
ax[1].hist([g for _, g in G], bins=np.linspace(0, .5, 11), stacked=True, color=CAT[:len(G)], ec='white', lw=1, label=[f'{k} ({len(g)})' for k, g in G])
ax[1].set(xlabel='distance to attractor (std)', ylabel='fixed points', title=f'(b) benchmark set, {len(B)} points'); ax[1].set_ylim(0, ax[1].get_ylim()[1] * 1.45); ax[1].legend(fontsize=7, loc='upper left', ncol=2, handlelength=1)
nu = B.nu.dropna(); ax[2].hist(nu, bins=np.linspace(0, max(2, nu.max()), 25), color=CAT[0], ec='white', lw=1)
ax[2].axvline(1, color=INK2, lw=1, ls='--'); ax[2].text(1.03, ax[2].get_ylim()[1] * .9, r'$\nu=1$', color=INK2, fontsize=8)
ax[2].set(xlabel=r'saddle quantity $\nu$', ylabel='saddle-foci', title=f'(c) {(nu < 1).sum()} of {len(nu)} have ' + r'$\nu<1$' + '\n(saddle-foci where it is defined)')
save(fig, 'fig01_benchmark.png')
