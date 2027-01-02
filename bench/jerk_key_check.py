"""Bring-up check of the jerk answer key (data/HARDWARE.md section 2 and rule 1): conditioning of the dz/dt fit (column-scaled), split-half
agreement of the key eigenvalues within one record, and rep 0 key against the mean of reps 1-4 for each board and setting.
Uses chaotic-jerk-circuit bench/fit_eq.py (JERK_BENCH, default ~/chaotic-jerk-circuit/bench) on /data/marty/bench-data/jerk."""
import sys, glob, os, numpy as np
sys.path.insert(0, os.environ.get('JERK_BENCH', os.path.expanduser('~/chaotic-jerk-circuit/bench')))
from fit_eq import load, fit_model, fixed_points, derivatives
rows = []
for p in sorted(glob.glob('/data/marty/bench-data/jerk/board*/*-run-sel*-r*.npz')):
    v, have, ev, meta = load(p)
    if not have.all() or meta.get('fw') is None: continue
    fs = meta['fs']; v = v[int(meta.get('discard_s', 2.0) * fs):]
    s, ds, keep = derivatives(v, fs); mask = keep & (s[:, 0] > -2.1); x, ym, z = s[mask].T; y = -ym
    m = fit_model(v, fs); d = m['d']
    M = np.c_[z, y, np.maximum(x - d, 0), np.minimum(x - d, 0), np.ones_like(x)]
    cond = np.linalg.cond(M / np.linalg.norm(M, axis=0))
    fps = fixed_points(m); fp = min(fps, key=lambda f: f['x'])  # x* < 0 branch
    h = len(v) // 2; halves = []
    for part in (v[:h], v[h:]):
        mm = fit_model(part, fs); f2 = min(fixed_points(mm), key=lambda f: f['x']); halves.append(np.sort_complex(np.array(f2['eig'])))
    e = np.sort_complex(np.array(fp['eig']))
    split = np.max(np.abs(halves[0] - halves[1]) / np.abs(e))
    rep = int(os.path.basename(p).split('-r')[-1].split('.')[0])
    rows.append((os.path.basename(os.path.dirname(p)), meta['sel'], rep, meta['fw'], cond, fp['x'], e, split))
import collections
print('board sel rep fw   cond   x*      split-half max rel eig diff')
for r in rows: print(f'{r[0]} {r[1]} {r[2]} {r[3]} {r[4]:7.1f} {r[5]:+.4f} {r[7]:.4f}')
g = collections.defaultdict(list)
for r in rows: g[(r[0], r[1])].append(r)
print('\nrep0 key vs mean of reps 1-4 (same session group), max rel eig diff:')
for k, v in g.items():
    k0 = [r for r in v if r[2] == 0]; ks = [r for r in v if r[2] > 0]
    if k0 and ks:
        m = np.mean([r[6] for r in ks], axis=0); print(k, f'{np.max(np.abs(k0[0][6] - m) / np.abs(m)):.4f}', 'n others', len(ks))
