# Evaluation plan: what is tuned on what (fixed 2026-12-15)

**Problem.** Through sweep 3 and the predictor, all 90 systems were used both to develop LQN and to score it. Those scores are development scores.

**Split, by system** (`bench/truth/split.csv`, made before the smoothing window or denoising was tuned):
- Development: 59 systems, 92 fixed points. All tuning happens here.
- Held out: 31 systems, 52 fixed points. `observe()` refuses them unless `SFD_FINAL=1`.

**Rules**
1. Freeze LQN and every competing method's settings on the development set, with equal tuning effort. Commit, then score the held-out set once.
2. Report development and held-out scores separately. Any change after the held-out run is reported as such.
3. Freeze and commit the LQN settings for the circuit before any circuit data is taken.
4. The final held-out run uses new random seeds.

**Limits to state in the paper**
- The held-out systems were already seen in sweeps 1-3, which led to the quadratic fit and k = 120. So this protects later choices only.
- Some held-out systems are close relatives of development ones (e.g. UnifiedChaotic and Lorenz, ChuaCubic and Chua, the Sprott family).
- 52 points is small: small gains will have wide intervals.

**Stronger test, proposed:** new parameter values for the benchmark systems, or systems outside dysts, with truth computed only after the freeze. The jerk circuit is the independent physical test.
