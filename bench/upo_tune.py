"""TISEAN upo on recordings: settings search on the same 8 DEVELOPMENT systems, noise levels and seed as so_flow_tune.py. -> results/upo-tune.{csv,txt}
One signal (first coordinate). Found = within 0.2 std of the point's first coordinate, which is easier than in 3-D: 'chance' is the share of the fair points that the same number of candidates drawn at random from the signal would hit."""
import itertools, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from protocol import observe
from so_flow_tune import NAMES, FAIR
from estimators.tisean_upo import upo
def job(a):
    name, z, step, m, v = a; ds = observe(name, noise=z, samples_per_period=100, n_periods=300, seed=3); x = ds.Y[:, 0]; sd = x.std(); err = ''
    try: C = [c for c in upo(x, ds.dt, step, m, v) if c[1] < .01]
    except Exception as e: C, err = [], repr(e)[:80]
    X = np.array([c[0] for c in C]); T = [(j, p['y'][0], max(np.real(p['eig']))) for j, p in enumerate(ds.fixed_points)]; tx = np.array([t[1] for t in T]); F = [t for t in T if (name, t[0]) in FAIR]
    hit = [t for t in F if len(X) and abs(X - t[1]).min() < .2 * sd]; gr = [abs(C[abs(X - t[1]).argmin()][2] - t[2]) < .1 * abs(t[2]) for t in hit]
    R = np.random.default_rng(0).choice(x, (500, max(len(X), 1)))
    return dict(system=name, noise=z, step=step, m=m, v=v, fair=len(F), found=len(hit), growth=sum(gr), n=len(X), false=int(sum(abs(tx - q).min() > .2 * sd for q in X)), chance=sum((abs(R - t[1]) < .2 * sd).any(1).mean() for t in F) if len(X) else 0., error=err)
if __name__ == '__main__':
    J = list(itertools.product(NAMES, (0., .01), (3, 10, 25), (2, 3, 5), (.05, .1, .2, .4)))
    with ProcessPoolExecutor(5) as ex: d = pd.DataFrame(ex.map(job, J))
    d.to_csv('../results/upo-tune.csv', index=False); print('errors:', (d.error != '').sum(), d.error[d.error != ''].unique()[:3])
    print(d.groupby(['step', 'm', 'v'])[['fair', 'found', 'chance', 'growth', 'n', 'false']].sum().assign(beyond=lambda q: q.found - q.chance).sort_values('beyond', ascending=False).round(1).to_string())
