"""Rules for picking k, scored on results/k_rule.csv (DEVELOPMENT systems only). A rule sees only what the record
shows: the patch radius at each k (std units), the noise estimate, and the eigenvalues at each k. It never sees truth.
  fixed 480       : today's setting
  radius rho      : the k whose patch radius is closest to rho std (rho tried over a grid; picked on these data)
  radius+noise    : as radius, but the target grows with the noise estimate: max(rho, c * sigma)
  plateau         : the k where the eigenvalues change least to the next k up or down (relative change)
  best (hindsight): the k with the smallest worst-eigenvalue error, a ceiling no rule can reach
Score: share of true points with every eigenvalue within 10% ('all 10%'), growth rate within 10%, median worst error,
with a 90% range from resampling whole systems."""
import json, numpy as np, pandas as pd
from scoring import share

d = pd.read_csv('../results/k_rule.csv')
d['ev'] = d.eig.map(lambda s: np.array([complex(a, b) for a, b in json.loads(s)]))
KEY = ['system', 'noise', 'turns', 'seed', 'point']


def plateau_pick(g):
    g = g.sort_values('k')
    if len(g) < 2: return g.index[0]
    E = [np.sort_complex(e) for e in g.ev]
    ch = [np.max(np.abs(E[i + 1] - E[i]) / np.maximum(np.abs(E[i]), 1e-9)) for i in range(len(E) - 1)]
    # change around each k: the smaller of the steps to its neighbours
    around = [ch[0]] + [min(ch[i - 1], ch[i]) for i in range(1, len(ch))] + [ch[-1]]
    return g.index[int(np.argmin(around))]


def radius_pick(g, rho, c=0., add=False):
    target = rho + c * g.sigma.iloc[0] if add else max(rho, c * g.sigma.iloc[0])
    return (g.radius - target).abs().idxmin()


def summarise(sel, label, out):
    for (z, t), q in sel.groupby(['noise', 'turns']):
        a, lo, hi = share(q.worst < .1, q.system); gr = share(q.growth < .1, q.system)[0]
        out.append(dict(rule=label, noise=z, turns=t, all10=a, lo=lo, hi=hi, growth10=gr, median_worst=q.worst.median(), n=len(q)))


if __name__ == '__main__':
    G = d.groupby(KEY); out = []
    summarise(d[d.k == 480], 'fixed 480', out)
    summarise(d.loc[G.worst.idxmin()], 'best (hindsight)', out)
    summarise(d.loc[[plateau_pick(g) for _, g in G]], 'plateau', out)
    # target radius rho0 + c * sigma: grid over both, picked on the pooled development data (logged)
    grid = {}
    for rho0 in (.5, .75, 1., 1.25, 1.5):
        for c in (0., 25., 50., 75., 100., 150., 200.):
            grid[(rho0, c)] = (d.loc[[radius_pick(g, rho0, c, add=True) for _, g in G]].worst < .1).mean()
    (rho0, c), v = max(grid.items(), key=lambda kv: kv[1])
    summarise(d.loc[[radius_pick(g, rho0, c, add=True) for _, g in G]], f'radius {rho0:g} + {c:g} sigma', out)
    pooled = {f'{a:g}+{b:g}s': round(x, 3) for (a, b), x in sorted(grid.items(), key=lambda kv: -kv[1])[:6]}
    best_c = c
    R = pd.DataFrame(out)
    print('best (rho0, c) on pooled development data:', pooled, '\n')
    for (z, t), q in R.groupby(['noise', 'turns']):
        print(f'noise {z:.0%}, {t} turns')
        for _, r in q.iterrows():
            print(f'   {r.rule:24s} all within 10% {r.all10:4.0%} [{r.lo:.0%}-{r.hi:.0%}]  growth {r.growth10:4.0%}  median worst {r.median_worst:6.1%}  (n {r.n})')
    R.to_csv('../results/k_rule_summary.csv', index=False)
