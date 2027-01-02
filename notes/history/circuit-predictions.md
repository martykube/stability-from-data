# Circuit predictions, written 2026-12-15, before any circuit data exists

Simulated jerk circuit, 5 kS/s, 40,000 samples, existing settings (k = 120, window = period/8), nothing tuned on it. `bench/history/jerk_prediction.py`, `bench/history/jerk_reach.py`.

1. **LQN should NOT beat the straight-line fit on the jerk board.** Near x* = +-1 the equations are exactly straight-line (|x| only bends at x = 0), and none of the 120 neighbours lay across the corner. Simulated: equal without noise; with 0.3-1 % noise the straight-line fit finds the points more often and is as accurate or better.
2. **The trajectory stays far from the fixed points:** closest approach about 0.75-0.87 std at the chaotic settings (A = 0.605, 0.625) and 1.1-1.5 std at the periodic ones (0.70, 0.833). The benchmark only includes points within 0.5 std, so this is a harder, extrapolating test.
3. **Without noise every setting works, chaotic or periodic,** once our own "within 1 std of the data" cutoff is lifted. So periodic data is not hopeless in principle; that cutoff hid it. With noise >= 0.3 %, neither periodic setting worked, and A = 0.625 was unreliable.
4. **So the result hinges on the board's real noise level,** which is not yet known. x* = +1 should be harder than x* = -1.

Consequence: the jerk board tests noise, drift and calibration. The curvature claim needs a smooth circuit (Lorenz).
