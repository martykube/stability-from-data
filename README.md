# stability-from-data

Working repo for a paper on recovering unstable fixed points and their eigenvalues
from time series, benchmarked against systems with known equations, two open-hardware chaotic
circuits, and real-world records. Goal: a paper of peer-reviewed journal quality.

- `notes/`: proposal, literature notes
- `bench/`: benchmark code (systems, truth, observation protocol, estimators)
- `data/`: experimental and climate data (large files not committed)
- `paper/`: manuscript
- `reproductions/`: reports reproducing published methods that came without code ([So et al. 1996](reproductions/so-1996.md), [Kobayashi et al. 2021](reproductions/kobayashi-2021.md))
- `notebooks/`: `lqn_step_by_step.ipynb`, the LQN method built one equation at a time, and how it can mislead

To run the notebook: `pip install jupyterlab numpy scipy matplotlib`, then `jupyter lab notebooks/lqn_step_by_step.ipynb`.

Before any evaluation run, and before pushing: `./check.sh`. It runs every notebook and checks each method's notebook against the evaluation code in `bench/`.

## Hardware lives in its own repo

The Chaotic Jerk Circuit (KiCad design, JLCPCB files, Pico 2 firmware, bench capture script, design-review and bench-guide pages) moved on 2026-12-14 to its own repository, **chaotic-jerk-circuit** (locally /data/marty/chaotic-jerk-circuit). Its history came with it. This repo keeps the benchmark, the paper and the notes. Circuit recordings will land in `data/bench/` here.
