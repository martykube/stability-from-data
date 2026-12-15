# stability-from-data (private)

Working repo for a paper on recovering unstable fixed points and their eigenvalues
from time series, benchmarked against systems with known equations, a purpose-built
circuit, and ENSO data. Target: Chaos, Solitons & Fractals.

- `notes/`: proposal, literature notes
- `bench/`: benchmark code (systems, truth, observation protocol, estimators)
- `data/`: experimental and climate data (large files not committed)
- `paper/`: manuscript

## Hardware lives in its own repo

The Chaotic Jerk Circuit (KiCad design, JLCPCB files, Pico 2 firmware, bench capture script, design-review and bench-guide pages) moved on 2026-12-14 to its own repository, **chaotic-jerk-circuit** (locally /data/marty/chaotic-jerk-circuit). Its history came with it. This repo keeps the benchmark, the paper and the notes. Circuit recordings will land in `data/bench/` here.
