"""Benchmark set: hyperbolic saddles / saddle-foci that the attractor comes near, from systems with a
finite, small set of fixed points. Writes truth/benchmark_set.csv."""
import csv, json, os
H = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(H, 'dysts_fixed_points.json')))
JAC_SUSPECT = {'DengLoladze', 'DoubleScrollJerk', 'DynasticCycle'}   # analytic jac != finite differences
rows = []
for r in R:
    if 'skipped' in r or not 1 <= r['n_fixed_points'] <= 8: continue
    if any(p['kind'] == 'nonhyperbolic' for p in r['fixed_points']): continue
    for i, p in enumerate(r['fixed_points']):
        if p['kind'] in ('saddle', 'saddle-focus') and p['dist_to_attractor'] < 0.5:
            rows.append(dict(system=r['name'], fp=i, dim=r['dim'], kind=p['kind'], n_unstable=p['n_unstable'],
                             dist=round(p['dist_to_attractor'], 4), nu=round(p['nu'], 4) if 'nu' in p else '',
                             lead_re=round(p['eig_re'][0], 6), lead_im=round(abs(p['eig_im'][0]), 6),
                             jac='finite-diff' if r['name'] in JAC_SUSPECT else ('analytic' if r['has_jacobian'] else 'finite-diff')))
with open(os.path.join(H, 'benchmark_set.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
print(len(rows), 'fixed points in', len({r['system'] for r in rows}), 'systems;',
      sum(r['kind'] == 'saddle-focus' for r in rows), 'saddle-foci,', sum(r['kind'] == 'saddle' for r in rows), 'saddles;',
      sum(1 for r in rows if r['nu'] != '' and r['nu'] < 1), 'with nu < 1')
