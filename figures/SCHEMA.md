# Figure inputs: the data contract (freeze item 7)

Every paper figure has a script here, written **before its data exists** (2026-12-26). Each script reads only the files
below, so the results runs must write them in this shape. `fake_data.py` writes a synthetic copy of every file to
`figures/fake/` (with a `FAKE` marker file) so each script can be run and checked now; any figure drawn from that
directory is stamped **FAKE DATA** across the plot. Real inputs go in `figures/data/`.

## scores.csv: one row per (method, readout, set, system, noise, seed, true point)
| column | meaning |
|---|---|
| method | `affine`, `lqn`, `so`, `upo`, `cubic`, `kobayashi`, `rknet`, `dynamix`, or a combination name |
| readout | `-` for most; DynaMix: `slow_point` or `trajectory` (both reported, Marty 2026-12-26) |
| set | `development`, `held_out`, `fresh_params` |
| system, point | as in `bench/truth/benchmark_set.csv` (`point` = `fp`) |
| noise, seed | measurement noise (fraction of std), seed |
| found, type_ok | booleans from `bench/scoring.py:score_run` |
| loc, worst, growth | from `score_run` (NaN when not found) |
| err_real, err_cre, err_cim | **signed** relative errors of the real eigenvalue of a saddle-focus, of Re and of Im of its complex pair (NaN for saddles or not found). **Not yet produced by `score_run`: the final runner must add them.** |
| false | false candidates in this record (same on every row of a record) |
| covered | the method's nominal 90 % interval on the worst eigenvalue covers the truth (NaN if the method gives none) |
| seconds | wall time for the record |

## forecast.csv: learned models only, one row per (method, set, system, noise, seed)
`method, set, system, noise, seed, forecast_err` (one-turn-ahead error in attractor std, as in `bench/dynamix_forecast_check.py`).

## circuit.csv and circuit_truth.csv
`circuit.csv`: `method, board, setting, run, quantity, estimate, lo, hi`, with `quantity` in `lam_r`, `re_c`, `im_c` (units 1/RC);
`lo, hi` the method's 90 % interval or NaN. `circuit_truth.csv`: `board, setting, quantity, truth, lo, hi` (calibrated 95 % band).

## wild.csv
`dataset, claim, prediction, outcome, note`; `claim` is the id in `notes/wild-predictions.md` (L1..L6, E1..E4, N1..N3),
`outcome` one of `pass`, `fail`, `no call`.
