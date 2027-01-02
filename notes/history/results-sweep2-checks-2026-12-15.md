# Sweep 2: extra checks, 2026-12-15

Supplements `results-sweep2-2026-12-15.md`. Script: `bench/history/sweep2_checks.py`; output: `results/history/sweep2-checks.txt`.
Intervals are bootstrap 95 % over systems, because points in one system and the two seeds aren't independent.

1. **The real-eigenvalue gap is not just an artifact of relative error.**
   - Dividing by a small real eigenvalue could have produced it. In absolute error the real eigenvalue is still worse in 62-71 % of estimates (59-69 % in relative error), and every interval excludes 50 %.
   - It depends on the eigenvalue ratio: where the real eigenvalue is under half the size of the complex pair, it is worse in relative but not in absolute error (k120, k60, naive-ols).
   - Scope: 115 3-D saddle-foci where both were scored, not all 123. The mechanism is still untested.
2. **The k tradeoff survives resampling.** k120 minus k30 in "all eigenvalues < 10 %": -6 points without noise, +6 to +9 at 0.3-1 %, +3 at 3 %. The 0.3 % interval touches zero, so that one is suggestive only. k = 120 was the largest size tried, so the optimum under noise may be larger.
3. **Distance to the attractor does matter, and interacts with noise.**
   - Without noise, the farthest points (0.15-0.5 std) do worst.
   - With 1 % noise, the closest points (<= 0.05 std) collapse for small neighbourhoods: k30 gets 8 % within 25 %, against 38 % at 0.05-0.15 std. k120 holds at 38 % vs 61 %.
   - Likely reason, untested: near the fixed point the flow is slow, so noise swamps the derivatives. Confound: the bins hold different systems, and the closest ones are also stiffer.
   - Sweep 1's "closest points are worst" came from map-T8. It did not hold for theiler-ols-gauss at zero noise and 50 samples per period.
4. **Spurious fixed points are a serious problem, and the headline scores don't count them.** On average each run returns at least 1.5-2 more fixed points than exist without noise, and 4-16 more at 1 % noise (k120 is best at 4.0). This is a lower bound. With real data nobody could tell which are false, so estimators need a rejection rule and the benchmark needs a precision metric.
