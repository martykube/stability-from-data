"""Table 1 (Results III, wild data): each pre-registered claim from results/EXPECTED_RESULTS.md section 3 and what happened. Markdown."""
import os
from common import load, HERE, is_fake
w = load('wild.csv'); out = os.path.join(HERE, 'out' + ('-fake' if is_fake() else ''), 'tab01_wild.md'); os.makedirs(os.path.dirname(out), exist_ok=True)
L = (['**FAKE DATA**', ''] if is_fake() else []) + ['| data set | claim | prediction | outcome | note |', '|---|---|---|---|---|']
L += [f'| {r.dataset} | {r.claim} | {r.prediction} | {r.outcome} | {r.note} |' for r in w.itertuples()]
n = w.outcome.value_counts(); L += ['', f"pass {n.get('pass', 0)}, fail {n.get('fail', 0)}, no call {n.get('no call', 0)} of {len(w)} claims."]
open(out, 'w').write('\n'.join(L) + '\n'); print('wrote', os.path.relpath(out, os.path.dirname(HERE)))
