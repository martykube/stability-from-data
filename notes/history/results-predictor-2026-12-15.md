# Scan, trust score and the smoothing window, 2026-12-15

Scripts: `bench/predictor.py` (`results/predictor.csv`, `predictor.txt`), `bench/history/window_check.py` (`results/history/window-check.txt`), `bench/history/walkthrough.py`, `walkthrough_page.py`.
Data: 90 systems, noise 0 / 1 %, 100 samples per period, 300 periods, 2 seeds; LQN k = 120, 13-sample window. 3,050 candidates.
"Real" = within 0.2 std of a true fixed point. "Good" = real and every eigenvalue within 10 %.

## 1. Scan: is there a fixed point here? (keep candidates reached by >= 3 of 40 starts)

| | Noise 0 | Noise 1 % |
|---|---|---|
| Accepted candidates that are real | 97.5 % | 92.3 % |
| Benchmark points located | 267 / 288 (93 %) | 193 / 288 (67 %) |
| Accepted candidates that are good | 74 % | 11 % |

Noise hurts the eigenvalues far more than the location.

## 2. Trust score from the data alone

- Best single features: bootstrap spread of the eigenvalues, and the shift when k goes 120 -> 240 (AUC about 0.96-0.98 at each noise level, smaller = better). Geometry (thinness, radius, nearest point) is much weaker.
- Logistic model, cross-validated by system: AUC 0.98 at both noise levels.
- Simple rule, thresholds fixed before seeing the full results (support >= 3, bootstrap < 10 %, k-shift < 10 %): noise 0, 93 % of accepted are good and 90 % of good ones are kept. Noise 1 %: only 19 of 2,528 accepted, 11 good.
- **Caution:** AUC flatters the noisy case, where only 1.6 % of candidates are good (about 40). The score mostly says "don't trust this", correctly. These checks measure variance; they can miss bias (noise-free Rossler passes them all and is 19 % off).

## 3. The smoothing window biases fast eigenvalues

Rossler, noise 0: real-eigenvalue error 0.2 % / 3.7 % / 19 % / 56 % for windows of 5 / 9 / 13 / 17 samples. Its contraction time is 0.18; the 13-sample window is 0.77.
Benchmark, noise 0, fitted at the true points: median real error on 122 saddle-foci 0.75 % -> 0.04 % going from window 13 to 5; all eigenvalues < 10 % for 74 % -> 81 % of points. With window 13, 0 of 13 points with |lambda|max x window > 8 succeed, vs 94 % below 1.
**But the real eigenvalue is still the worse one in 64 % of cases**, so the window explains much of the size of the error, not the asymmetry. At 1 % noise short windows are worse (2.8 % vs 10 % good).

## Next
Choose the window from the estimated |lambda|; denoise with a model, then LQN; look for returns near located saddle-foci (the global question).
