# Sweep 3: curvature correction and spurious fixed points, 2026-12-15

**Setup.** `bench/history/sweep.py sweep3`, commit 42d1cdb.
- **Scope:** 144 benchmark fixed points in 90 systems; full state; 300 periods.
- **Conditions:** noise 0 / 1 %; 50 / 100 samples per period; seeds 0–2.
- **Estimators:** Savitzky–Golay derivatives with Gaussian weights. Affine (ols) or local quadratic (quad) fit; k = 120 or 240.
- **Size:** 6,912 rows, 0 crashes, 3.5 h.
- **Intervals:** bootstrap 95 % over systems.

## 1. Curvature is the dominant error without noise

| Estimator (noise 0) | All eigenvalues < 10 % | Median real error | Median complex error |
|---|---|---|---|
| sg-ols-gauss-k120 | 28 % | 20–25 % | 10–11 % |
| **sg-quad-gauss-k120** | **74 %** | **1.0–1.1 %** | **0.4 %** |
| sg-quad-gauss-k240 | 71 % | 1.5 % | 0.6 % |

- **Effect size:** the quadratic minus affine difference is **+42 percentage points, 95 % CI [+33, +52]**.
- **What it means:** a local affine fit absorbs the second-order terms of the vector field into its Jacobian. Fitting them explicitly and reading the Jacobian off the linear term at the centre removes most of the error.
- **Asymmetry:** the real/complex error ratio stays about 2–2.5× (real worse in 66–69 % of rows), so curvature explains the *size* of the clean-data error but not the asymmetry.

## 2. With 1 % noise, the curvature fix no longer pays

| Estimator (noise 1 %) | All eigenvalues < 10 % | Median real error | Median complex error |
|---|---|---|---|
| sg-ols-gauss-k120 | 13–16 % | 29–31 % | 12–13 % |
| sg-quad-gauss-k120 | 10–11 % | 44–45 % | 13–16 % |
| sg-quad-gauss-k240 | 18–20 % | 27–31 % | 7.7 % |

- **Effect size:** quad-k240 minus ols-k120 is +3.6 pp, 95 % CI [−2.9, +10.5]. **Not significant.**
- Variance dominates. The quadratic fit has more parameters, so it needs larger neighbourhoods.
- The real eigenvalue stays poor (27–45 %) while the complex pair improves. Under noise the asymmetry *grows*: real is worse in 75–79 % of rows.
- Leading suspect for the real eigenvalue under noise: errors-in-variables attenuation.

## 3. Spurious fixed points and a simple rejection rule

**Counts per run:** estimates matching some true fixed point vs not.
- Without filtering, precision is only 0.28–0.76; noisy quadratic fits invent about 10 fixed points per run.
- **Rule:** keep only fixed points reached from at least 3 of the 40 starts. This raises precision to **0.74–0.96**, at a cost in true points: quad k120 at 1 % noise keeps 1.4 of 4.0 matched estimates.
- Precision, raw → after the support ≥ 3 rule:

| Estimator | Noise 0 | Noise 1 % |
|---|---|---|
| ols-k120 | 0.57 → 0.79 | 0.46 → 0.80 |
| quad-k120 | 0.76 → 0.96 | 0.28 → 0.93 |
| quad-k240 | 0.76 → 0.95 | 0.40 → 0.93 |

- **Next:** score recall of benchmark points *after* rejection, so that it's one honest number.

## Paper-level statements this supports (pending more seeds / noise levels)

- On clean data, curvature, not sampling or noise, is what limits local Jacobian estimates. A local quadratic fit recovers every eigenvalue within 10 % for about three quarters of 144 benchmark fixed points, against about a quarter for the affine fit.
- At 1 % noise no local method tried does better than about 20 %, and the real eigenvalue of saddle-foci is the weak point. This is the regime where learned global models (Phase 3) have to prove themselves.
- Precision has to be part of the benchmark. Unfiltered local estimators report many non-existent fixed points.

## Next

- Errors-in-variables correction for the noisy regime: TLS on the quadratic model, or deconvolution of the regressor noise.
- Adaptive k.
- Recall after rejection.
- Phase 3.

## Correction: the pooled 74 % is inflated by exactly quadratic systems

`bench/history/quadratic_check.py`, output `results/history/quadratic-check.txt`. 44 of 90 systems (79 of 144 fixed points) have exactly quadratic vector fields; a local quadratic fit has no truncation bias there.

| Class (noise 0, k120) | Fixed points | Affine | Quadratic fit (LQN) |
|---|---|---|---|
| Quadratic | 79 | 30 % | 90 % |
| Cubic | 33 | 20 % | 54 % |
| Non-polynomial / higher | 32 | 33 % | 54 % |

Gain: +56 pp [42, 69] quadratic; +29 pp [17, 42] not quadratic (bootstrap over systems). The effect is real but about half as large outside the favourable class. The same home advantage applies to any polynomial regression (SINDy, Kobayashi's cubic step). The algorithm is now called **Local Quadratic Newton (LQN)**.
