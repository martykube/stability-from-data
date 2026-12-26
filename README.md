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

## An open research kit

Each repository stands on its own, and together they hold everything needed to reproduce the stability-from-data results and to go further.

| Repository | What it gives you |
|---|---|
| [stability-from-data](https://github.com/martykube/stability-from-data) | The benchmark: test systems with exact answers, estimators (classical, fitted-modern, pretrained zero-shot), scoring and calibration checks, and the paper |
| [chaotic-jerk-circuit](https://github.com/martykube/chaotic-jerk-circuit) | A chaotic circuit whose saddle focus and eigenvalues follow from its component values |
| [chaotic-lorenz-circuit](https://github.com/martykube/chaotic-lorenz-circuit) | An analog Lorenz system that measures its own equations |
| [tisean](https://github.com/martykube/tisean) | TISEAN 3.0.1, the classical nonlinear time-series toolkit, with fixes, modern builds and tests |
| [tisean-archive](https://github.com/martykube/tisean-archive) | Every TISEAN version since 2007, buildable today, for reproducing published results |
| [backprop-1993](https://github.com/martykube/backprop-1993) | The 1993 neural-network modelling of copper electrodissolution, rebuilt with today's tools |

The circuit repositories make a board, record it, and give its true answer with an uncertainty. The estimators that try to recover that answer from the recording, and the scoring, live in stability-from-data.

**Hardware:** each circuit repository has what you need to have the board made by a PCB fabricator (KiCad design plus JLCPCB Gerber, BOM and placement files; only a few parts to hand-solder, and the next revisions aim for none), its Pico 2 firmware, capture and live-view tools, and the derivation and uncertainty of its true fixed points and eigenvalues. Recordings land in `data/bench/` here. (The jerk circuit moved out of this repo on 2026-12-14 with its history.)

**Planned:** a Rössler circuit with controlled noise injection (see `notes/rossler-circuit.md`); not needed for the first paper.
