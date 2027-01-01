# Scanner scores on the development systems

`bench/history/scan_eval.py` -> `results/scan-dev.{txt,csv}`. 59 systems, 100 samples per period, 300 periods, one seed (3). DEVELOPMENT scores: k and grades were designed on these systems. "Real" = within 0.2 std of a true fixed point.

| Input | Noise | Points found anywhere | Found as grade A | Grade A that are real | Right type (real A's) | Candidates per run |
|---|---|---|---|---|---|---|
| Full state | 0 | 98 % | 93 % | 97 % | 97 % | 2.7 |
| Full state | 1 % | 72 % | 52 % | 88 % | 90 % | 24 |
| Full state | 3 % | 59 % | 38 % | 83 % | 95 % | 29 |
| One signal | 0 | 53 % | 40 % | 71 % | 91 % | 2.9 |
| One signal | 1 % | 43 % | 27 % | 78 % | 81 % | 3.5 |
| One signal | 3 % | 40 % | 19 % | 74 % | 78 % | 3.3 |

- Grade C under noise is almost all false (1-2 % real); B is 10-14 %. Leaning to false positives costs about 20 useless candidates per run.
- Rates grade, full state, 1 % noise: "good" has all eigenvalues within 10 % in 5 of 8, "rough" within 40 % in 68 % of 22, "not reliable" within 40 % in 17 % of 29. The order is right; "good" is rare.
- **One signal is the weak spot.** It misses half the points even without noise, and its "good" grade is overconfident: within 10 % only 32 % of the time. The embedding (3 delays, lag = period/8) was not tuned. The wild data are mostly single signals.
