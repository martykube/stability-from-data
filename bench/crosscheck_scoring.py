"""Cross-check: the scorer written out in notebooks/scoring.ipynb against bench/scoring.py, on 2000 random made-up records."""
import itertools, json, sys
import numpy as np
from scoring import score_run, share

g = {'np': np, 'itertools': itertools}
for c in json.load(open('../notebooks/scoring.ipynb'))['cells']:
    src = ''.join(c['source'])
    if c['cell_type'] == 'code' and src.startswith(('def miss', 'def pair', 'def mark_', 'def share')):
        exec(src[:min(src.index(s) for s in ('\n\nprint(', '\n\nfor ', '\n\nm = ', '\n\nmade_up') if s in src)], g)
rng = np.random.default_rng(0); bad = 0


def eigs(d):
    z = rng.normal(0, 3, 1) + 1j * rng.normal(0, 3, 1)
    return np.r_[z, z.conj(), rng.normal(0, 3, d - 2)]


for _ in range(2000):
    d = rng.integers(2, 5); s = rng.uniform(.5, 5, d); T = [(rng.normal(0, 1, d) * s, eigs(d)) for _ in range(rng.integers(1, 4))]
    C = [((T[rng.integers(len(T))][0] + rng.normal(0, rng.choice([.05, .15, 1]), d) * s), 1, eigs(d)) for _ in range(rng.integers(0, 6))]
    (a, ca), (b, cb) = g['mark_record'](C, T, s), score_run(C, T, s)
    ok = ca == cb and all(p['found'] == q['found'] and (not p['found'] or (p['type_ok'] == q['type_ok'] and np.allclose([p['loc'], p['worst'], p['growth']], [q['loc'], q['worst'], q['growth']]))) for p, q in zip(a, b))
    bad += not ok
good, sysn = rng.random(50) < .4, rng.integers(0, 12, 50); same = np.allclose(g['share'](good, sysn), share(good, sysn)); bad += not same
print(f'{"SAME" if not bad else "DIFFERENT"}: {2000 - bad} of 2000 random records scored the same; shares and ranges agree: {same}'); sys.exit(bool(bad))
