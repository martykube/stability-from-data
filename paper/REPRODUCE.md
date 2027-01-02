# Reproduce every number and figure in the paper

One line per figure or number: command, settings, data, expected value, run time. Lines marked TBD are filled in
when the scored runs exist.

The paper and this file are released together. The scored runs are made from a tagged release; the paper is written
afterwards and released as a new minor version that cites the tag whose run produced its numbers. In semantic
versioning terms a new paper version is a non-breaking enhancement (minor: it adds, and changes no frozen result), not a bug fix
(patch) and not a change to a method (major) (`PROTOCOL.md`, Versions).

On other hardware a rerun can flip a point that sits right at a pass/fail threshold (tiny floating-point differences
between processors), while the totals agree: rerunning the wild checks on a second machine flipped a few points and left
every summary number unchanged. The scored-run harness records the CPU, OS and `requirements.lock` hash next to `scores.csv`.

| item | command | settings / data | expected | run time |
|---|---|---|---|---|
| Fig. 1 | `figures/fig01_benchmark.py` | `bench/truth/dysts_fixed_points.json`, `benchmark_set.csv` | 175 flows; 144 points (21 saddles, 123 saddle-foci); 108 of 115 with nu < 1 | < 10 s |
| Fig. 2 | `figures/fig02_headline.py` | `figures/data/scores.csv` from the frozen methods | TBD | TBD |
| Fig. 3a, 3b | `figures/fig03_accuracy_map.py held_out` | scores.csv + truth | TBD | TBD |
| Fig. 4 | `figures/fig04_biased_eigenvalue.py held_out` | scores.csv | TBD | TBD |
| Fig. 5 | `figures/fig05_skill_vs_accuracy.py held_out` | forecast.csv, scores.csv | TBD | TBD |
| Fig. 6 | `figures/fig06_precision.py held_out` | scores.csv | TBD | TBD |
| Fig. 7 | `figures/fig07_coverage.py` | scores.csv | TBD | TBD |
| Fig. 8 | `figures/fig08_circuit.py` | circuit.csv, circuit_truth.csv | TBD | TBD |
| Table 1 | `figures/tab01_wild.py` | wild.csv | TBD | TBD |
