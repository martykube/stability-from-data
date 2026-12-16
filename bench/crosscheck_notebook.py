"""Cross-check: the notebook's LQN and the evaluation code (estimators/local.py) are separate code lines. Same data in, same answer out?
Two levels: (1) both get identical positions and velocities, so only the method is compared; (2) both get only the raw noisy
signal, so smoothing, search and the near-the-data check are compared too, through Local.iterate as the evaluations use it."""
import sys, contextlib, io, json
import numpy as np
from estimators.local import Local
sys.path.insert(0, '../notebooks')
import lqn_helpers as hp

def notebook_functions():
    want = ('def pick_neighbors', 'def fit_velocity', 'def lqn(', 'def smooth('); g = {'np': np, 'hp': hp}
    for cell in json.load(open('../notebooks/lqn_step_by_step.ipynb'))['cells']:
        src = ''.join(cell['source'])
        if cell['cell_type'] == 'code' and src.startswith(want):
            exec(src[:min([src.index(s) for s in ('\nc = np.array', '\na, J, Q = fit_velocity(X, V', '\ncurved = lqn') if s in src] or [len(src)])], g)
    return g

def production(X, V, k, gap):
    e = Local(np.arange(len(X)) * 1., X, k=k, theiler=gap, weight='gauss', fit='quad', deriv=2)
    e.P, e.D, e.s = X, V, X.std(0); e.Z = X / e.s
    from scipy.spatial import cKDTree
    e.tree = cKDTree(e.Z); return e

def raw_production(Y, start, k, window, gap, h):
    return Local(h * np.arange(len(Y)), Y, k=k, theiler=gap, weight='gauss', fit='quad', deriv='both', window=window).iterate(start)

def raw_notebook(g, Y, start, k, window, gap, h):
    X, V = g['smooth'](Y, window, h); r = g['lqn'](X, V, start, k, gap, tol=1e-6)
    if r['ending'] != 'settled' or np.linalg.norm((X - r['point']) / X.std(0), axis=1).min() > 1: return None
    return r['point'], r['eig']

def search(e, c, tol=1e-4, rounds=30):
    c = np.array(c, float)
    for n in range(1, rounds + 1):
        A, b = e.fit_affine(c); new = np.linalg.solve(A, -b); step = np.linalg.norm((new - c) / e.s); c = new
        if step < tol: return 'settled', c, np.linalg.eigvals(A)
        if np.linalg.norm((c - e.P.mean(0)) / e.s) > 50: break
    return 'no answer', None, None

if __name__ == '__main__':
    g = notebook_functions(); X, V = hp.brusselator_data(); cases = [('Brusselator', X, V, [1.5, 2.4], 20, 0), ('Brusselator', X, V, [.5, 4.], 20, 0)]
    sig = hp.rossler_signal()
    for lab, level in (('clean', 0), ('1% noise', .01)):
        P, D = hp.smooth(hp.add_noise(sig, level, np.random.default_rng(0)), 9)
        for k in (120, 480): cases.append((f'Rossler {lab}', P, D, [3., -3., 1.], k, 26))
    cases.append(('Lorenz clean', *hp.lorenz_data(), [7., 7., 25.], 120, 20))
    bad = 0
    for name, X, V, c, k, gap in cases:
        nb = g['lqn'](X, V, c, k, gap); e = production(X, V, k, gap); pr = search(e, c)
        same_n = len(e.neighbours(np.array(c))[1]); s = X.std(0)
        if nb['ending'] == 'settled' and pr[0] == 'settled':
            dp = np.linalg.norm((nb['point'] - pr[1]) / s); de = abs(np.sort_complex(nb['eig']) - np.sort_complex(pr[2])).max(); ok = dp < 1e-6 and de < 1e-5
            msg = f'point differs {dp:.1e} std, eigenvalues {de:.1e}   {np.round(nb["point"], 3)} {np.round(nb["eig"], 3)}'
        else: ok = (nb['ending'] == 'settled') == (pr[0] == 'settled'); msg = f"notebook: {nb['ending']}, evaluation code: {pr[0]}"
        bad += not ok; print(f'{"SAME" if ok else "DIFFERENT":9s} {name:17s} k={k:3d} (evaluation code found {same_n}) {msg}')
    for name, Y0, h, gap in (('Rossler', sig, hp.H, 26), ('Lorenz', hp.lorenz_data()[0], .01, 20)):
        for level in (0, .003, .01):
            for k, window in ((120, 9), (480, 13)):
                Y = hp.add_noise(Y0, level, np.random.default_rng(0)); s = Y.std(0); n = same = 0; worst = [0, 0]
                for c in Y[np.random.default_rng(1).choice(len(Y), 12, replace=False)]:
                    a, b = raw_notebook(g, Y, c, k, window, gap, h), raw_production(Y, c, k, window, gap, h)
                    if a is None or b is None: same += a is b; continue
                    d = [np.linalg.norm((a[0] - b[0]) / s), abs(np.sort_complex(a[1]) - np.sort_complex(b[1])).max()]; n += 1; same += d[0] < 1e-5 and d[1] < 1e-4; worst = np.maximum(worst, d)
                bad += same < 12; print(f'{"SAME" if same == 12 else "DIFFERENT":9s} raw {name} {level:.1%} noise, k={k}, window {window}: {same}/12 starts agree, {n} gave an answer, worst point {worst[0]:.0e}, eigenvalue {worst[1]:.0e}')
    print('true: Brusselator (1,3) .5+-.866i; Rossler .097+-.995i, -5.687; Lorenz (8.485,8.485,27) .094+-10.194i, -13.855'); sys.exit(bool(bad))
