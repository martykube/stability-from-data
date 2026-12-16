"""Cross-check: the patch detector in notebooks/patch_detector.ipynb against scan.find_candidates. Raw signal in, same candidates and votes out?
Development systems only."""
import json, sys
import numpy as np
from crosscheck_notebook import notebook_functions, hp
from scan import find_candidates

g = notebook_functions(); g['h'] = .01
for c in json.load(open('../notebooks/patch_detector.ipynb'))['cells']:
    src = ''.join(c['source'])
    if c['cell_type'] == 'code' and src.startswith(('def land', 'def keep_good', 'def group')): exec(src.split('\n\nresults =')[0].split('\n\npoints =')[0].split('\n\ncandidates = group')[0], g)
bad = 0
for name, Y0, h, gap in (('Lorenz', hp.lorenz_data()[0], .01, 20), ('Rossler', hp.rossler_signal(), hp.H, 26)):
    for level in (0, .01):
        Y = hp.add_noise(Y0, level, np.random.default_rng(1)); X, V = g['smooth'](Y, 13, h)
        a = g['group'](g['keep_good'](g['land'](X, V, 40, 240, gap, 2), X), X.std(0)); b = find_candidates(Y, h, 13, 240, gap, 40, 2)
        ok = [v for _, v in a] == [v for _, v in b] and all(np.allclose(p, q, atol=1e-5) for (p, _), (q, _) in zip(a, b)); bad += not ok
        print(f'{"SAME" if ok else "DIFFERENT":9s} {name} {level:.0%} noise: notebook votes {[v for _, v in a]}, evaluation code {[v for _, v in b]}')
sys.exit(bool(bad))
