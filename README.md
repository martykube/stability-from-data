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

To run the notebooks:

```
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r requirements-notebooks.txt
jupyter lab notebooks/
```

`requirements-notebooks.txt` adds JupyterLab and real-time collaboration (several people, or a person and an assistant, editing one notebook at once; changes made to the file on disk show up in the open notebook).

Before any evaluation run, and before pushing: `./check.sh`. It runs every notebook and checks each method's notebook against the evaluation code in `bench/`.

## Related repositories

These repositories are parts of one larger project: testing how well the stability of a system can be estimated from its data. Each is useful on its own. All are work in progress: the boards have just arrived and are not yet brought up, and the paper is a draft.

**Who might want this:**
- **Researchers** working on data-driven dynamics (system identification, fixed-point and eigenvalue estimation, pretrained dynamics models) who want real, noisy data with a known answer.
- **Teachers** of nonlinear dynamics, control or circuits who want a bench demo of chaos where every equation follows from the parts.
- **Students and hobbyists** who want to build a chaotic circuit and follow it from schematic to eigenvalues.
- **Anyone reproducing** older nonlinear time-series results with TISEAN.

| Repository | What it gives you |
|---|---|
| [stability-from-data](https://github.com/martykube/stability-from-data) | The benchmark: test systems with exact answers, estimators (classical, fitted-modern, pretrained zero-shot), scoring and calibration checks, and the paper draft |
| [chaotic-jerk-circuit](https://github.com/martykube/chaotic-jerk-circuit) | A chaotic circuit whose saddle focus and eigenvalues follow from its component values |
| [chaotic-lorenz-circuit](https://github.com/martykube/chaotic-lorenz-circuit) | An analog Lorenz system that measures its own equations |
| [tisean](https://github.com/martykube/tisean) | TISEAN 3.0.1, the classical nonlinear time-series toolkit, with fixes, modern builds and tests |
| [tisean-archive](https://github.com/martykube/tisean-archive) | Every TISEAN version since 2007, buildable today, for reproducing published results |
| [backprop-1993](https://github.com/martykube/backprop-1993) | The 1993 neural-network modelling of copper electrodissolution, rebuilt with today's tools |

The circuit repositories make a board, record it, and give its true answer with an uncertainty. The estimators that try to recover that answer from the recording, and the scoring, live in stability-from-data.

**Hardware:** each circuit repository has what you need to have the board made by a PCB fabricator (KiCad design plus JLCPCB Gerber, BOM and placement files; only a few parts to hand-solder, and the next revisions aim for none), its Pico 2 firmware, capture and live-view tools, and the derivation and uncertainty of its true fixed points and eigenvalues. Recordings land in `data/bench/` here. (The jerk circuit moved out of this repo on 2026-12-14 with its history.)

**Planned:** a Rössler circuit with controlled noise injection (see `notes/rossler-circuit.md`); not needed for the first paper.
