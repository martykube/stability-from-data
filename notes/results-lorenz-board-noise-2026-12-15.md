# Does LQN beat the straight-line fit on simulated Lorenz-board data? (2026-12-15, before ordering)

`bench/lorenz_board_noise.py`: full state, 200,000 samples, 3 seeds, k in {120, 500, 2000}, 3 windows, 270 runs. Noise levels 0.08 % / 0.25 % are ASSUMED for an averaged / bare Pico ADC.

- Yes at <= 0.25 % noise, with k = 2000: all three windows gave every C+- eigenvalue within 10 % (best medians 0.4 % and 3.9 %; straight-line best 10 % and 7.9 %).
- About even at 0.5 % (10 % vs 7.7 %); at 1 % the straight-line fit wins (4.6 % vs 18 %).
- Origin: straight-line fit never worked; LQN worked at 0 and 0.08 % only.
- With the CURRENT k = 120, LQN loses at every nonzero level tested. Best-of-grid is picked knowing the answer, so optimistic.
- TODO before the Jan 8 freeze, development systems only: choose k from the data, without the truth.
