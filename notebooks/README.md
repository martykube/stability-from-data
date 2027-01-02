# Notebooks

One explainer per method, plus how answers are scored. Each notebook works on development systems only, shows the
method with the code next to the math, and runs from top to bottom in under three minutes. They are for reading and trying
things; the evaluations themselves run from `bench/`, and `bench/METHODS.md` says what is frozen.

## Where to start

1. `scoring.ipynb`: what every method hands in (candidate points with eigenvalues) and how it is marked.
2. `lqn.ipynb`: LQN, the primary method, built one equation at a time.
3. `patch_detector.ipynb`: where LQN looks first on a record nobody has labelled.
4. `confidence.ipynb`: a 90 % radius for every LQN eigenvalue, checked on the development systems.

Then any of the others, in any order.

## All notebooks

| Notebook | What it shows | Method (`bench/METHODS.md`) | Checked against `bench/` by |
|---|---|---|---|
| `scoring.ipynb` | the scoring rules, written out | all | `bench/crosscheck_scoring.py` |
| `lqn.ipynb` | LQN step by step (data and plots from `lqn_helpers.py`) | 2 | `bench/crosscheck_notebook.py` |
| `patch_detector.ipynb` | the search for starting points | 2 (search) | `bench/crosscheck_patch.py` |
| `confidence.ipynb` | confidence radius for LQN eigenvalues | 2 | runs the evaluation code directly |
| `so_transform.ipynb` | So's transform: make the fixed points pile up | 3 | runs the evaluation code directly |
| `tisean_upo.ipynb` | TISEAN `upo`, the classic tool, scored like the others | 5 | runs the built `upo` binary |
| `rknet.ipynb` | Kevrekidis-group network: learn the vector field, then study it | 7 | runs the evaluation code directly |
| `kobayashi_reservoir.ipynb` | Kobayashi's reservoir: learn a stand-in, then study it | 8a, 8b | runs the evaluation code directly |
| `pretrained_models.ipynb` | pretrained forecasters (DynaMix, Panda): do they know the fixed points? | 10-15 | reads the saved results in `results/`; built by `build_pretrained_models.py` |
| `fitted_models.ipynb` | fitted models (SINDy, RKNet, the reservoir) and all methods side by side | 6-8 | reads the saved results in `results/`; built by `build_fitted_models.py` |
| `readouts_explained.ipynb` | how we ask DynaMix and Panda for data: short forecasts, long forecast, restarts | 11-15 | built by `build_readouts_explained.py` |

- **Three notebooks are generated.** `pretrained_models.ipynb`, `fitted_models.ipynb` and `readouts_explained.ipynb` are written by their
  `build_*.py` scripts; edit the script, not the notebook. `readouts_explained` needs the forecast caches
  (`results/*_cache/`, not in git) for its pictures; without them it prints the summary tables only.
- **All of them run in CI.** `check.sh` executes every notebook and every cross-check, and fails on any error or an
  unfilled placeholder. `./check.sh --update` re-executes the notebooks in place, refreshing the outputs stored in git.
- **The circuit answer keys are not here.** The notebooks that fit each board's equations live in the board
  repositories, next to the code they explain: `notebooks/` in chaotic-jerk-circuit and chaotic-lorenz-circuit.
- **Opening them:** `pip install -r requirements-notebooks.txt`, then JupyterLab (README, "Running it").
