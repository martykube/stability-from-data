"""Fig. 8 (Results III, the jerk circuit): estimates against the calibrated truth band across the 8 damping settings.
Rows = quantity (lambda_r, Re and Im of lambda_c, units 1/RC); columns = method. Gray band = truth (all boards);
dots = median over runs per board, whiskers = run-to-run range."""
import numpy as np, matplotlib.pyplot as plt
from common import load, save, BAND, CAT, METHOD_LABEL
c = load('circuit.csv'); t = load('circuit_truth.csv'); Q = [('lam_r', r'$\lambda_r$'), ('re_c', r'Re $\lambda_c$'), ('im_c', r'Im $\lambda_c$')]
ms = sorted(c.method.unique()); fig, ax = plt.subplots(3, len(ms), figsize=(2.3 * len(ms) + .6, 5.4), sharex=True, sharey='row', constrained_layout=True, squeeze=False)
for k, m in enumerate(ms):
    for r, (q, name) in enumerate(Q):
        a = ax[r, k]; tb = t[t.quantity == q].groupby('setting').agg(lo=('lo', 'min'), hi=('hi', 'max'))
        a.fill_between(tb.index, tb.lo, tb.hi, color=BAND, lw=0, step='mid', label='truth band')
        e = c[(c.method == m) & (c.quantity == q)]
        for b, g in e.groupby('board'):
            s = g.groupby('setting').estimate; x = np.array(sorted(g.setting.unique())) + (b - 3) * .08
            a.vlines(x, s.min(), s.max(), color=CAT[0], lw=.8, alpha=.6); a.plot(x, s.median(), 'o', ms=2.5, color=CAT[0])
        if r == 0: a.set_title(METHOD_LABEL.get(m, m))
        if k == 0: a.set_ylabel(name)
fig.supxlabel('damping setting (A from 0.571 to 0.833)', fontsize=8); ax[0, 0].legend(fontsize=6); save(fig, 'fig08_circuit.png')
