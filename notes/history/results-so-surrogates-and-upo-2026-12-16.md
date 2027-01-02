# So's scrambled-data filter, and TISEAN upo on all 59 development systems (2026-12-16)

**So + surrogates** (`bench/so_surrogates.py`, 20 surrogates per record): the filter barely helps. False points per run 6.0 -> 4.3 (no noise), 6.2 -> 4.0 (1 %), 6.1 -> 3.7 (3 %), while found drops 92 -> 90 %, 86 -> 82 %, 81 -> 77 %. Eigenvalues unchanged (20 / 17 / 5 % all within 10 %). Most false piles beat every surrogate, so the scrambled copies are too easy to beat on flows. Keeping only piles at 60 % of the tallest does more (0.5-1.0 false per run).

**upo vs LQN vs So, first coordinate only** (`bench/history/upo_rematch.py`; upo sees one signal, the others the full state):

| Noise | Method | Found (chance) | Growth rate within 10 % | False per run |
|---|---|---|---|---|
| 0 | LQN | 95 % (32 %) | 67 % | 0.00 |
| 0 | So, 60 % piles | 79 % (26 %) | 24 % | 0.10 |
| 0 | upo, growth settings | 68 % (29 %) | 11 % | 0.59 |
| 1 % | LQN | 88 % (30 %) | 47 % | 0.01 |
| 1 % | upo, growth settings | 69 % (29 %) | 10 % | 0.61 |
| 3 % | LQN | 73 % (25 %) | 33 % | 0.00 |
| 3 % | So, 60 % piles | 76 % (29 %) | 10 % | 0.36 |
| 3 % | upo, growth settings | 68 % (29 %) | 9 % | 0.64 |

upo is steady across noise but weak on growth rates; on the 8 tuning systems it looked better (29/32 found), so part of that was tuning luck. Not yet fair: LQN from one signal.
