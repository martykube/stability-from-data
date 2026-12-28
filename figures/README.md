# Paper figures

One script per figure, written before its data exists (freeze item 7, 2026-12-26). Inputs and their columns: `SCHEMA.md`.

    ./make_all.sh --fake    # synthetic inputs -> out-fake/, every plot stamped FAKE DATA (checks the scripts)
    ./make_all.sh           # real inputs in figures/data/ -> out/

| figure | paper section | script | input | status |
|---|---|---|---|---|
| Fig. 1 benchmark: fixed points per flow, distance to attractor, nu | 4.1 | `fig01_benchmark.py` | truth tables | **real data now** |
| Fig. 2 headline: all eigenvalues within 10 %, per method, noise, set | 5 | `fig02_headline.py` | scores.csv | script ready |
| Fig. 3a/3b accuracy against distance to attractor and nu | 5 | `fig03_accuracy_map.py` | scores.csv + truth | script ready |
| Fig. 4 the biased eigenvalue: signed errors of lambda_r, Re, Im | 5 | `fig04_biased_eigenvalue.py` | scores.csv (err_* columns) | script ready (scorer gives err_* since 2026-12-26) |
| Fig. 5 forecast skill against fixed-point accuracy | 6 | `fig05_skill_vs_accuracy.py` | forecast.csv + scores.csv | script ready |
| Fig. 6 found and false fixed points | 5-6 | `fig06_precision.py` | scores.csv | script ready |
| Fig. 7 interval coverage | 5 (RQ3) | `fig07_coverage.py` | scores.csv (covered) | needs intervals from the methods that give them |
| Fig. 8 jerk circuit against the calibrated truth band | 7.1 | `fig08_circuit.py` | circuit.csv, circuit_truth.csv | script ready |
| Table 1 wild data: each pre-registered claim and its outcome | 7.2 | `tab01_wild.py` | wild.csv | script ready |

Not scripted here (not data plots): the board photo or render, and the one-signal/two-views figure (section 4.4).
The tuning budget table is `notes/tuning-log.md`.

Choices to confirm (Marty): the 10 % headline threshold; held_out as the default set for Figs. 3-6; which methods give intervals for Fig. 7.
