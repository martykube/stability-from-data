# So vs LQN vs the pair, 59 development systems (2026-12-16)

`bench/rematch.py` -> `results/rematch.{csv,txt}`. 2 noise seeds, full state, fair points only. LQN: k 480, both smoothed, hover, 3+ votes of 40. So: kappa 0.03, 60 neighbours, top 8 piles, no surrogate test yet. Settings chosen on development systems: not final scores.

| Noise | Method | Found | All eigenvalues within 10 % | Growth rate within 10 % | False per run |
|---|---|---|---|---|---|
| 0 | LQN | 93 % | 62 % | 68 % | 0.04 |
| 0 | So | 92 % | 20 % | 27 % | 6.0 |
| 0 | Pair | 92 % | 58 % | 55 % | 6.0 |
| 1 % | LQN | 86 % | 41 % | 48 % | 0.10 |
| 1 % | So | 86 % | 17 % | 26 % | 6.2 |
| 1 % | Pair | 86 % | 35 % | 40 % | 6.2 |
| 3 % | LQN | 69 % | 16 % | 34 % | 0.08 |
| 3 % | So | 81 % | 5 % | 11 % | 6.1 |
| 3 % | Pair | 81 % | 12 % | 27 % | 6.1 |

- The 8-system probe favored the pair only because LQN ran there with the old strict rule. With hover, LQN alone does as well or better, except that So finds more points at 3 % (at the cost of six false ones).
- Keeping only So's tallest piles (60 % of the tallest) cuts false points to 0.5-1.0 per run but also drops found to 73 / 68 / 65 %.
- Next for So, to be fair: its own surrogate test as the filter.
