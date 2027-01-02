# Sweep 1 (first accuracy pass), 2026-12-14

**Setup.** `bench/history/sweep.py`, commit after 420742c; data in `results/history/sweep1.csv`.
- **Scope:** 144 benchmark fixed points in 90 systems; full-state observation.
- **Conditions:** noise 0 / 1 %; 50 / 200 samples per period; 300 periods; seed 0.
- **Estimators:** 4 untuned local estimators, all with k = 60 neighbours.
- **Scoring:** a point counts as "found" if the location error is under 0.2 attractor std. Eigenvalues are matched one-to-one by minimum total distance.

**Size:** 2,304 rows, 0 crashes.

| Estimator | Noise | Samples/period | Found | Median complex-pair error | Median real error | All eigenvalues < 10 % | Type correct |
|---|---|---|---|---|---|---|---|
| theiler-ols-gauss | 0 | 50 | 85 % | 6.4 % | 7.1 % | 33 % | 89 % |
| theiler-ols-gauss | 0 | 200 | 88 % | 6.2 % | 10.6 % | 35 % | 85 % |
| naive-ols | 0 | 50 | 87 % | 6.8 % | 9.9 % | 32 % | 87 % |
| map-T16 | 0 | 50 | 84 % | 7.6 % | 17.3 % | 24 % | 84 % |
| theiler-ols-gauss | 1 % | 50 | 90 % | 16.7 % | 29 % | 8 % | 77 % |
| map-T16 | 1 % | 50 | 83 % | 13.2 % | 42 % | 15 % | 82 % |
| naive-ols | 1 % | 200 | 63 % | 55 % | 98 % | 1 % | 40 % |
| theiler-ols-gauss | 1 % | 200 | 75 % | 37 % | 55 % | 2 % | 60 % |
| map-T16 | 1 % | 200 | 83 % | 15.1 % | 37 % | 6 % | 78 % |

(Full table: rerun the summary snippet in the commit message.)

## What it says (first pass, one seed, untuned; hints, not results)

1. **Without noise, the plain local derivative fit is decent.**
   - The complex pair comes out at about 6 % median error, the real eigenvalue at 7–11 %.
   - Only about a third of fixed points get every eigenvalue within 10 %.
2. **Noise plus fine sampling breaks the derivative-based estimators.** At 1 % noise and 200 samples per period, naive-ols finds 63 % of the points with a 98 % median real-eigenvalue error. The derivative-free map estimators degrade gracefully: they find 83 % with a 15 % complex-pair error. This is the expected 1/h noise amplification, and it's the argument for map/DMD-type and weak-form estimators.
3. **The real eigenvalue is consistently harder than the complex pair.** Pooled over all saddle-foci, estimators and conditions, the median errors are 21 % (real) vs 12 % (complex). This is the asymmetry RQ3 predicted. It needs the mechanism worked out: a fast stable direction that the data barely samples, plus curvature.
4. **Distance to the attractor is not monotone.** For map-T8, the closest points (≤ 0.05 std) have the *largest* median error, 65 %, against 27 % for 0.05–0.15 std. This doesn't fit the simple story, so check it next. Possible confounds: those systems may be stiffer, or the trajectory passes so close that a single pass dominates the neighbourhood.
5. **Coverage:** for 83 of 144 points, at least one estimator gets every eigenvalue within 10 % in at least one condition. The other 61 are the hard set, worth characterizing on their own.

## Next

- Tune the neighbourhood size (k) and τ, adaptively, per fixed point.
- Add more estimators: weak-form/integral, Savitzky–Golay derivatives, fixed TLS, the So et al. transform, Kawatsu's manifold-distance weighting.
- Run several seeds to get error bars; then sweep more noise and sampling levels, plus delay embedding.
- Investigate finding 4 (distance) and the hard set.
- Phase 3 (learned global models) after that.
