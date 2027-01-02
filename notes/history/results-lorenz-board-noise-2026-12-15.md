# Does LQN beat the straight-line fit on simulated Lorenz-board data? (2026-12-15, before ordering)

`bench/history/lorenz_board_noise.py`: full state, 200,000 samples, 3 seeds, k in {120, 500, 2000}, 3 windows, 270 runs. Noise levels 0.08 % / 0.25 % are ASSUMED for an averaged / bare Pico ADC.

- Yes at <= 0.25 % noise, with k = 2000: all three windows gave every C+- eigenvalue within 10 % (best medians 0.4 % and 3.9 %; straight-line best 10 % and 7.9 %).
- About even at 0.5 % (10 % vs 7.7 %); at 1 % the straight-line fit wins (4.6 % vs 18 %).
- Origin: straight-line fit never worked; LQN worked at 0 and 0.08 % only.
- With the CURRENT k = 120, LQN loses at every nonzero level tested. Best-of-grid is picked knowing the answer, so optimistic.
- TODO before the Jan 4 freeze, development systems only: choose k from the data, without the truth.

## Rerun 2026-12-16 after the settling bug (REPLACES the numbers above)

Same 270 runs; searches must now settle (strict rule), velocity-only smoothing. Best of grid, so still optimistic.

| Noise | Wing centers, every eigenvalue within 10 %: LQN / straight line | Origin: LQN / straight line |
|---|---|---|
| 0 | 100 % / 33 % | 100 % / 0 |
| 0.08 % | 100 % / 33 % | 100 % / 0 |
| 0.25 % | 83 % / 33 % | 100 % / 0 |
| 0.5 % | 50 % / 50 % | 0 / 0 |
| 1 % | 17 % / 50 % | 0 / 0 |

LQN's wins use k 500 to 2000. With k = 120 it still fails at every nonzero level. Conclusion unchanged and a little better at the origin: the board is worth measuring if noise stays at or below about 0.25 %. To repeat with the final frozen settings (both smoothed, hover).
