# Sweep 2, 2026-12-15

**Setup.** `bench/history/sweep.py sweep2`, commit 5b5ad26.
- **Scope:** 144 benchmark fixed points in 90 systems; full-state observation; 300 periods.
- **Conditions:** noise 0 / 0.3 / 1 / 3 %; 25 / 50 / 100 / 200 samples per period; seeds 0 and 1.
- **Estimators:** 7 local estimators.
- **Size:** 32,256 rows, 0 crashes, about 2.4 h on 8 cores.
- **Figure:** `results/history/fig-sweep2.png`. "Good" means found (location < 0.2 std) and every eigenvalue within 10 %.

| Estimator | Found | Good (all eigenvalues < 10 %) | Median complex-pair error | Median real error | s / dataset |
|---|---|---|---|---|---|
| sg-ols-gauss-k120 | 86 % | 18.1 % | 12.7 % | 32 % | 10.1 |
| sg-ols-gauss-k60 | 87 % | 17.0 % | 14.4 % | 35 % | 2.6 |
| sg-tls-gauss-k60 | 82 % | 15.7 % | 21.6 % | 51 % | 2.6 |
| sg-ols-gauss-k30 | 85 % | 14.9 % | 17.7 % | 40 % | 0.8 |
| naive-ols | 79 % | 13.9 % | 20.2 % | 46 % | 0.1 |
| map-T16 | 83 % | 12.8 % | 16.5 % | 46 % | 2.6 |
| map-T32 | 81 % | 11.3 % | 21.7 % | 49 % | 2.8 |

(Pooled over all conditions.)

## Findings (two seeds, untuned; firmer than sweep 1)

1. **Local estimators recover the full spectrum for a minority of fixed points, even without noise.**
   - At 0 % noise, at most 38 % of points get every eigenvalue within 10 % (sg-ols-gauss-k30, 200 samples per period).
   - At 1 % noise, at most 17 %; at 3 %, at most 8 %.
   - That's the headline baseline the learned models (Phase 3) and better local methods have to beat.
2. **Neighbourhood size is a bias–variance tradeoff, and it shows.**
   - Without noise, small neighbourhoods win: k30 beats k120 (35–38 % vs 28–29 % at 50–200 samples per period). Curvature bias dominates.
   - With noise, large ones win: at 1 %, k120 scores 13–17 % vs k30's 4–10 %. Variance dominates.
   - So an adaptive k is the obvious next estimator.
3. **Fine sampling plus noise hurts raw finite differences.**
   - naive-ols at 0.3 % noise drops from 20 % good at 50 samples per period to 7 % at 200. Savitzky–Golay derivatives remove most of this: k120 stays at 23–27 %.
   - With smoothed derivatives, the derivative-free map estimators no longer have an advantage. (In sweep 1 they did, against raw differences.)
4. **The real-eigenvalue asymmetry is robust.**
   - On saddle-foci, the median real-eigenvalue error is 1.6–2.0× the complex-pair error at every noise level: 11 vs 7 % at 0 %; 18 vs 9 % at 0.3 %; 29 vs 15 % at 1 %; 51 vs 28 % at 3 %.
   - The real eigenvalue is worse in 65–66 % of rows, with the same fraction in both seeds.
   - This is RQ3's asymmetry, now across 123 saddle-foci, 7 estimators and 2 seeds.
   - Mechanism still to test: the stable real direction is the one the attractor contracts along fastest, so neighbourhoods are thin in that direction (errors in variables); plus curvature.
5. **Error rises with stiffness** (eigenvalue magnitude spread; Spearman 0.43 in sweep 1). Distance to the attractor matters less once the estimator is reasonable.

## Next

- Adaptive k: choose the neighbourhood by a local bias–variance criterion.
- Test the asymmetry mechanism: neighbourhood extent along each eigenvector vs the error in that eigenvalue.
- Add estimators: weak/integral form, the So et al. transform, Kawatsu weighting.
- Single-variable delay embedding sweep.
- Phase 3: learned global models (SINDy, reservoir, neural ODE) on the same conditions. Test Kobayashi et al.'s claim that global models beat direct estimation.

## Mechanism test for finding 4 (`bench/history/mechanism.py`, `results/history/mechanism.csv`)

**Setup:** 102 3-D saddle-foci; noise 0, 100 samples per period, seed 0; sg-ols-gauss-k30. Neighbourhoods are taken around the true fixed point and projected onto the true eigenvectors. "Thinness" = spread along the real eigenvector ÷ spread in the complex plane.

**Results:**
- Neighbourhoods *are* thin along the real direction (median ratio 0.47).
- Thinness correlates with the real-eigenvalue error (Spearman −0.22, p = 0.03).
- But it does **not** explain the asymmetry, log(real error / complex error): ρ = −0.07, p = 0.46.
- Nor does the eigenvalue ratio |λr|/|Re λc|: ρ = −0.02, p = 0.81.

**Verdict:** the thin-neighbourhood hypothesis is at most a minor contributor. The asymmetry is robust, but its cause is still open. Next candidates:
1. Curvature along the real direction, i.e. a second-order term the affine fit absorbs. Test by fitting a quadratic local model and comparing.
2. A time-scale effect: the derivative smoothing window vs 1/|λr|.
3. Error in eigenvector alignment rather than in the eigenvalues themselves.

*Note (2026-12-15): a parallel resumed session is adding `notes/history/results-sweep2-checks-2026-12-15.md`. Per that session, the real-eigenvalue gap also holds in absolute error, distance to the attractor interacts with noise (which qualifies my finding 5), and the runs return spurious fixed points that the scores don't count. The next sweep will add a false-positive metric.*
