# Choosing k from the record (2026-12-18, development systems only, NOT final)

`bench/k_rule.py` -> `results/k_rule.csv`; `bench/k_rule_analyse.py` -> `results/k_rule_summary.csv`.
59 development systems, full state, 0/1/3% noise, 100/300/1000 turns (100 samples per turn), seed 3. Candidates located
as the scanner does (k 480, both smoothed, hover, >= 3 votes of 40), then each refitted at k = 120, 240, 480, 960, 1920.
Score: share of true points with every eigenvalue within 10%.

## The problem is real

With noise, fixed k 480 gets WORSE as the record gets longer: 1% noise 68% -> 49% -> 35%; 3% noise 60% -> 23% -> 11%
(100 -> 300 -> 1000 turns). More passes put the 480 neighbours on passes ever closer to the point, the patch shrinks
(median radius 4.2 -> 1.5 -> 0.7 std), and noise dominates the fit. The best k in hindsight stays at 57-73%.

Best patch radius in hindsight: clean records about 1 std (best k 120 -> 240 -> 480 with length); noisy records 1.5-4 std,
best k = the largest tried (1920 at 1000 turns, the edge of the grid).

## Rules tried

| noise, turns | fixed 480 | radius 0.75 + 200 sigma | plateau | best (hindsight) |
|---|---|---|---|---|
| 0%, 100 / 300 / 1000 | 69 / 66 / 75% | 71 / 66 / 73% | 68 / 69 / 76% | 79 / 76 / 78% |
| 1%, 100 / 300 / 1000 | 68 / 49 / 35% | 57 / 59 / 64% | 63 / 63 / 50% | 67 / 73 / 73% |
| 3%, 100 / 300 / 1000 | 60 / 23 / 11% | 57 / 58 / 48% | 57 / 57 / 15% | 58 / 68 / 57% |

- radius rule: k whose patch radius (k-th neighbour, std units) is closest to rho0 + c * sigma, sigma = noise estimated
  from the record (raw minus smoothed). rho0 and c picked on the pooled development data; c = 200 is the EDGE of the grid.
- plateau: k where the eigenvalues change least to the next k. Good on clean or short records, fails on long noisy ones.
- Caveat: n differs a little between rules (a refit at some k can lose the point); compare on common points next time.

## Next

1. Larger k for long records (3840, 7680) and c beyond 200: the noisy optimum is at the grid edge.
2. Hybrid: plateau when the record is short (k capped by passes), radius rule otherwise; or radius rule with a floor.
3. Compare on common points; then freeze the rule (before Jan 4) and rerun the confidence calibration with it.
