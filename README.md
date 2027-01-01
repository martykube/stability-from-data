# stability-from-data

A ground-truth benchmark for recovering unstable fixed points and their eigenvalues from measured data: simulated
systems with exact answers, two open-hardware chaotic circuits whose answers follow from their own recordings, and real
records where the answer is unknown. Every method is frozen, with its settings, before any scored data is run. The
paper draft is `paper/draft.md`; the rules are `PROTOCOL.md`; what is frozen is `bench/FROZEN_METHODS.md`.

## Where to start

| If you want to | Read |
|---|---|
| the paper | `paper/draft.md` (full draft), `paper/short.md` (short version) |
| the rules, fixed in advance | `PROTOCOL.md` |
| every method and setting that runs in the scored runs, with the evidence for each | `bench/FROZEN_METHODS.md` (Tables 1-3 at the top) |
| the predictions for the real (wild) records, written before they are opened | `notes/wild-predictions.md` |
| how each number and figure is reproduced | `REPRODUCE.md` |
| the main method built one equation at a time | `notebooks/lqn_step_by_step.ipynb` |

## The paper, section by section

| Draft section | Code | Results and notebooks |
|---|---|---|
| 2.1 fixed points from one signal; 4.1 shared steps | delay embedding `bench/embed_rule.py`; patch detector `bench/scan.py`; neighbour rule `bench/krule.py`; confidence `bench/confidence.py` | `results/embed_rule.txt`, `results/confidence-calibration-krule.txt`; notebooks `patch_detector`, `confidence` |
| 3 choosing the methods; 4.2-4.3 the methods | `bench/estimators/`: `local.py` (straight line, LQN), `so.py` + `so_transform.py`, `tisean_upo.py`, `sindy.py`, `rknet.py`, `reservoir.py`, `dynamix.py` (DynaMix's slow points); the pretrained forecasts read by LQN (DynaMix and Panda, methods 11-15) run in their check scripts, `bench/dynamix_trajectory_check.py`, `bench/panda_trajectory_check.py`, `bench/short_forecast_check.py` and `bench/restart_check.py`, until the scored-run harness gathers them in one file; the frozen LQN pipeline `bench/lqn.py` | one notebook per method (`lqn_step_by_step`, `so_transform`, `tisean_upo`, `rknet`, `kobayashi_reservoir`, `models_review`, `readouts_explained`); tuning evidence in `bench/*_tune.py` and `bench/*_check.py`, cited row by row in FROZEN_METHODS |
| 4.2 LQN against published methods | `bench/so_ikeda*.py`, `bench/kobayashi*.py` | `reproductions/` (So et al. 1996, Kobayashi et al. 2021) |
| 4.4 scoring | `bench/scoring.py` | notebook `scoring`; cross-check `bench/crosscheck_scoring.py` |
| 5.1 simulated systems | `bench/protocol.py` (records, noise, sampling; held-out systems locked); truth and split in `bench/truth/` | `bench/truth/benchmark_set.csv`, `split.csv`, `dysts_fixed_points.json` |
| 5.2 open circuits | the answer keys: notebooks `jerk_ode_fit`, `lorenz_cal_fit` (cross-checked against the board repos); `bench/make_manifest.py` hashes the scored records | board recordings are not in git (to Zenodo at submission) |
| 5.3 wild data | `data/wild/fetch.py` (source, date, licence, SHA-256); the two checks `bench/wild_checks.py`; the time-scale rule tested in `bench/coarse_check.py` | `data/wild/`, `results/wild_checks.txt`, `results/coarse_check.txt` |
| 6 protocol, freeze, chain of custody | `requirements.lock` (hashed); external code and weights pinned in `bench/pinned.py`, fetched by `bench/ext/fetch.sh`; `check.sh` (CI) | `PROTOCOL.md` |
| 7 expected results | the development checks behind each number (FROZEN_METHODS, last column) | `results/` |
| 8 results | the scored-run harness (to come) writes `scores.csv`; figure scripts in `figures/`, written before the data | `figures/SCHEMA.md` |

## Folders

| Folder | What is there |
|---|---|
| `bench/` | the frozen methods and shared steps, and the development evidence for every frozen choice; `bench/history/` holds the development scripts nothing frozen relies on |
| `bench/estimators/` | one file per method family |
| `bench/truth/` | exact fixed points and eigenvalues of the simulated systems, the benchmark set, the held-out split |
| `bench/ext/`, `bench/tisean/` | pinned external code (DynaMix, Panda) and the TISEAN `upo` build |
| `results/` | outputs of the evidence scripts, each cited by FROZEN_METHODS, PROTOCOL or the draft; `results/history/` holds outputs of the history scripts; model caches (`*_cache/`) are regenerated, not committed |
| `notebooks/` | one explainer per method and per answer key; `check.sh` runs them all and checks them against `bench/` |
| `figures/` | figure and table scripts, written before the data, with fake data to test them |
| `data/wild/` | the real records (or their fetch script and hashes); `data/bench-fake/` is simulated board data for tests |
| `notes/` | live notes (wild predictions, schedule, evaluation plan, circuit predictions, pretrained corpus, next paper); `notes/literature/` the literature passes; `notes/history/` dated results notes and the proposal |
| `paper/` | the draft, the short version, the reference tracker |
| `reproductions/` | reproductions of published methods that came without code |

## Running it

```
python3 -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements.lock
pip install -r requirements-notebooks.txt      # JupyterLab, to open the notebooks
bench/ext/fetch.sh                             # DynaMix and Panda at their pinned commits and weights (only for those methods)
python data/wild/fetch.py --fetch              # the wild records from their pinned sources, checked against their SHA-256
./check.sh                                     # every notebook and cross-check; run before any evaluation and before pushing
```

Time and space: `check.sh` takes about 10 minutes on a GitHub runner. `bench/ext/fetch.sh`
needs `uv` and downloads about 8 GB, nearly all of it Panda's own PyTorch environment (weights 274 MB; DynaMix is small);
skip it unless you run the pretrained models. The evidence scripts write regenerable caches under `results/*_cache/`, 40-100
MB each. Each script's docstring gives its steps and settings; the long ones take `WORKERS` and `FIRST`
(run on the first few systems only) from the environment.

`requirements-notebooks.txt` adds JupyterLab with real-time collaboration (several people, or a person and an assistant,
editing one notebook at once).

## Related repositories

These repositories are parts of one larger project: testing how well the stability of a system can be estimated from its data. Each is useful on its own. All are work in progress: the boards are built and recording, the methods are frozen, and the paper is a draft.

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
| [tisean-archive](https://github.com/martykube/tisean-archive) | Every TISEAN version since 2007, buildable today, for reproducing published results |
| [backprop-1993](https://github.com/martykube/backprop-1993) | The 1993 neural-network modelling of copper electrodissolution, rebuilt with today's tools |

The circuit repositories make a board, record it, and give its true answer with an uncertainty. The estimators that try to recover that answer from the recording, and the scoring, live in stability-from-data.

**Hardware:** each circuit repository has what you need to have the board made by a PCB fabricator (KiCad design plus JLCPCB Gerber, BOM and placement files; only a few parts to hand-solder, and the next revisions aim for none), its Pico 2 firmware, capture and live-view tools, and the derivation and uncertainty of its true fixed points and eigenvalues. Recordings stay with each board's capture setup and go to Zenodo at submission; the scored ones are hashed here by `bench/make_manifest.py`. (The jerk circuit moved out of this repo on 2026-12-14 with its history.)

**Planned:** a Rössler circuit with controlled noise injection (see `notes/rossler-circuit.md`); not needed for the first paper.
