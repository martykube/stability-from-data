# stability-from-data

A survey and benchmark for recovering unstable fixed points and their eigenvalues from time series data: simulated
systems with exact answers, two open-hardware chaotic circuits whose answers follow from their own recordings, and real
records where the answer is unknown.

All of the work and its results are self-contained and reproducible in this repository. The methods are chosen, and their settings tuned, on a development set of simulated systems. The locked-down methods are then evaluated across simulated and experimental data sets, some with known answers and some without.

The rules are in `PROTOCOL.md`, which links the methods (`bench/METHODS.md`), the data sets (`data/DATASETS.md`) and the expected results (`results/EXPECTED_RESULTS.md`).

Every scored run is made from a tagged code release; fixes and additions are new releases under semantic versioning (`PROTOCOL.md`).

## Running it

```
git clone https://github.com/martykube/stability-from-data.git && cd stability-from-data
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

## Where to start

| If you want to | Read |
|---|---|
| the paper | `paper/paper.md` (the main text, about three pages), `paper/draft.md` (the long version, to become the supplement), `paper/one-paragraph.md` and `paper/one-page.md` (short versions) |
| what is fixed before any scored run, and the rules | `PROTOCOL.md` (the index: methods, data sets, expected results, rules); `data/DATASETS.md`; `results/EXPECTED_RESULTS.md`; the circuit boards' detail in `data/HARDWARE.md` |
| every method and setting that runs in the scored runs, with the evidence for each | `bench/METHODS.md` (the methods, their locked settings, the shared steps, scoring, where each runs) |
| the predictions for the real (wild) records, written before they are opened | `results/EXPECTED_RESULTS.md` section 3 |
| how each number and figure in the paper is reproduced | `paper/REPRODUCE.md` |

## Folders

| Folder | What is there |
|---|---|
| `bench/` | the frozen methods and shared steps, and the development evidence for every frozen choice; `bench/history/` holds the development scripts nothing frozen relies on |
| `bench/estimators/` | one file per method family |
| `bench/truth/` | exact fixed points and eigenvalues of the simulated systems, the benchmark set, the held-out split |
| `bench/ext/`, `bench/tisean/` | pinned external code (DynaMix, Panda) and the TISEAN `upo` build |
| `results/` | `EXPECTED_RESULTS.md`, the predictions written before any scored run; outputs of the evidence scripts, each cited by `bench/METHODS.md`, PROTOCOL or the draft; `results/history/` holds outputs of the history scripts; model caches (`*_cache/`) are regenerated, not committed |
| `notebooks/` | one explainer per method (the answer-key notebooks live in the board repos); `check.sh` runs them all and checks them against `bench/` |
| `figures/` | figure and table scripts, written before the data, with fake data to test them |
| `data/` | `DATASETS.md`, the frozen data sets; `HARDWARE.md`, the circuit boards behind the circuit data; `wild/`, the real records (or their fetch script and hashes) |
| `notes/` | live notes (wild predictions, schedule, evaluation plan, circuit predictions, pretrained corpus, next paper); `notes/literature/` the literature passes; `notes/history/` dated results notes and the proposal |
| `paper/` | the draft, the short version, the reference tracker, and `REPRODUCE.md` (the command behind every figure and number) |
| `reproductions/` | reproductions of published methods that came without code |

## Related repositories

These repositories are parts of one larger project: testing how well the stability of a system can be estimated from its data. Each is useful on its own. All are work in progress: the boards are built and recording, the methods are frozen, and the paper is a draft.

**Who might want this:**
- **Researchers** working on data-driven dynamics (system identification, fixed-point and eigenvalue estimation, pretrained dynamics models) who want real, noisy data with a known answer.
- **Teachers** of nonlinear dynamics, control or circuits who want a bench demo of chaos where every equation follows from the parts.
- **Students and hobbyists** who want to build a chaotic circuit and follow it from schematic to eigenvalues.

| Repository | What it gives you |
|---|---|
| [stability-from-data](https://github.com/martykube/stability-from-data) | The benchmark: test systems with exact answers, estimators (classical, fitted-modern, pretrained zero-shot), scoring and calibration checks, and the paper draft |
| [chaotic-jerk-circuit](https://github.com/martykube/chaotic-jerk-circuit) | A chaotic circuit whose saddle focus and eigenvalues follow from its component values |
| [chaotic-lorenz-circuit](https://github.com/martykube/chaotic-lorenz-circuit) | An analog Lorenz system that measures its own equations |

The circuit repositories make a board, record it, and give its true answer with an uncertainty. The estimators that try to recover that answer from the recording, and the scoring, live in stability-from-data.

**Hardware:** each circuit repository has what you need to have the board made by a PCB fabricator (KiCad design plus JLCPCB Gerber, BOM and placement files; only a few parts to hand-solder, and the next revisions aim for none), its Pico 2 firmware, capture and live-view tools, and the derivation and uncertainty of its true fixed points and eigenvalues. Recordings stay with each board's capture setup and are deposited on Zenodo at the release of the scored run; the scored ones are hashed here by `bench/make_manifest.py` (`data/DATASETS.md` section 5).
