# Methods

The methods and models we benchmark, the shared analysis steps they use, how their output is scored, where each one
runs, and the settings each runs at. Every setting was chosen on the 59 development systems only; the evidence column
points to the tuning run behind it.

## 1. The methods

Every method takes a recorded time series and returns the unstable fixed points it finds, each with its location and
eigenvalues. We sort the methods by two questions, because these are the lines along which the field's approaches
differ, and the benchmark is built to compare them fairly.

- **Local or global?** A *local* method fits only the data near a candidate fixed point: the trajectory passes close by,
  and the fit describes the flow there. A *global* method builds a model of the whole dynamics first, then finds that
  model's fixed points. Local methods are the classical approach; global models are the modern one.
- **Fitted or pretrained?** A *fitted* method learns from the record in front of it and nothing else. A *pretrained*
  model was trained beforehand on many other systems and is used as is ("zero-shot"), given the record only as context.

Two more columns explain how each result is produced and used:

- **Read by.** Some models give fixed points directly ("itself"). Others only produce a trajectory: a forecast, or the
  reservoir's predictions. We read fixed points off that trajectory with one of two frozen methods, exactly as off a
  measured record, which tests whether the model's own dynamics carry the stability information:
  - **LQN** reads the forecasts and short pieces (8a, 11-15): it needs the trajectory only near each point.
  - **SINDy** reads the reservoir's 300-turn free run (8b): one polynomial fit to the whole trajectory, which is
    Kobayashi et al.'s own route (a cubic fit to the model's trajectory). In development it read the free run better
    than LQN did: 14 against 10 % within 10 % at 0 % noise, 52 against 44 % at 1 % (`results/reservoir_check.txt`).
  - 8a and 8b are one method, the reservoir, with two readouts, so the paper counts 13 methods.
- **Role.** LQN is the primary method, the straight-line fit is the baseline, and the rest are comparisons, one or two
  of each kind. Why each plays its part is set out below the table.

Each method runs two ways: on the **full state** (every variable recorded, which the simulated systems and the circuits
allow) and on **one signal**, rebuilt into three dimensions by delay embedding (the usual situation with real
measurements, and the only one the wild records allow). The full state shows what a method can do at best; the gap to
one signal is what a single measurement costs.

Thirteen methods are run (numbers 4 and 9 were dropped, section 7).

| # | Method | Kind | Read by | Output | Role |
|---|---|---|---|---|---|
| 1 | Straight-line local fit | local, fitted to the record | itself | point + eigenvalues | baseline |
| 2 | **LQN** (local quadratic) | local, fitted to the record | itself | point + eigenvalues | **primary**; the only method with signed wild predictions |
| 3 | So et al. transform | local, fitted to the record | itself | point + eigenvalues | comparison |
| 5 | TISEAN `upo` | local, fitted to the record; one signal only | itself | growth rate only | standard tool |
| 6 | SINDy | global, fitted to the record | itself | point + eigenvalues | comparison |
| 7 | Kevrekidis network (RKNet) | global, fitted to the record | itself | point + eigenvalues | comparison |
| 8a | Kobayashi reservoir, pieces | global, fitted to the record | **LQN** | point + eigenvalues | comparison |
| 8b | Kobayashi reservoir, free run | global, fitted to the record | **SINDy** | point + eigenvalues | comparison |
| 10 | DynaMix, slow points | global, pretrained | itself | point + eigenvalues | negative result |
| 11 | DynaMix forecast | global, pretrained | **LQN** | point + eigenvalues | comparison |
| 12 | DynaMix short forecasts | global, pretrained | **LQN** | point + eigenvalues | comparison |
| 13 | Panda forecast | global, pretrained | **LQN** | point + eigenvalues | comparison; the forecast's collapse is reported |
| 14 | Panda short forecasts | global, pretrained | **LQN** | point + eigenvalues | comparison |
| 15 | Restarts | short pieces from a source (true record, reservoir, DynaMix, Panda) | **LQN** | point + eigenvalues | secondary |

### Why LQN is the primary method

LQN is classical mathematics that can be analysed line by line. Near a candidate point it fits the flow itself,
dY/dt ≈ b + A (Y − c) + quadratic terms, by weighted least squares on the neighbours the trajectory supplies as it
passes close by (at most one neighbour per pass). The fixed point follows from a Newton step on the fitted polynomial,
and the eigenvalues are those of the fitted Jacobian there. Every output is a closed-form function of one
least-squares fit.

Three of the methods are the same idea, a polynomial fit of the flow, differing only in reach and order: the
straight-line fit (local, degree 1), LQN (local, degree 2) and SINDy (global, degree 3, sparse). Side by side they show
what the curvature terms buy near the point, and what one fit over the whole attractor gains or loses.

Because LQN is a single local fit:

- **Its errors can be worked out in advance.** A straight-line fit is biased by the flow's curvature across the
  neighbourhood; the quadratic terms absorb that curvature, which is why LQN holds up in neighbourhoods wide enough
  to average the noise down. The trade-off between noise and curvature sets the neighbourhood size (the k rule,
  section 3).
- **Each eigenvalue carries its own confidence,** from the scatter of the fit and the size of the neighbourhood
  (section 3).
- **Nothing is trained.** No network, no learned weights: the same record and settings give the same answer.
- **Every step can be read.** `notebooks/lqn.ipynb` builds it one equation at a time, next to the code;
  `bench/lqn.py` is the single implementation every script calls.

LQN is not new: it continues the local-fit line of So et al. (1996, 1997), whose second-order transform anticipates
the quadratic terms. Its role is the strongest classical method we could build, so that the comparison with global
and pretrained models is against a fair standard, not a straw man. Its failure modes are understood in advance, which
is why the signed wild-data predictions are LQN's.

### Why the others

- **Straight-line fit (1), the baseline.** LQN's exact steps with the quadratic terms removed: it shows what the
  curvature terms buy.
- **Established local tools (3, 5).** The So et al. transform is the published local method closest to LQN; TISEAN
  `upo` is the standard software, reading one signal and reporting only a growth rate.
- **Fitted global models (6-8).** One of each modern family: sparse regression (SINDy), a neural network inside an
  integrator (the Kevrekidis network, 1993), and reservoir computing (Kobayashi et al., 2021), read two ways. SINDy
  also serves as a reader, of the reservoir's free run (8b).
- **Pretrained models (10-14).** The two published dynamics models usable zero-shot on our records, DynaMix and
  Panda. DynaMix is read three ways (its own slow points, a long forecast, short forecasts), Panda two (a long
  forecast, short forecasts), and both again in the restarts.
- **Restarts (15), secondary.** Short model pieces started near each candidate the patch detector finds on the true
  record, read by LQN: whether a model helps when it only has to run briefly near the point.

## 2. Locked settings, method by method

| # | Method | Settings | Decision | Evidence |
|---|---|---|---|---|
| 1 | Straight-line local fit | local affine fit at the k rule; LQN's shared steps, no tuning of its own | 2026-12-29 | `bench/estimators/local.py` (fit 'ols') |
| 2 | LQN | the shared steps (section 3) | frozen since 2026-12-16 | `bench/lqn.py` (the one implementation every script calls); `notebooks/lqn.ipynb` |
| 3 | So et al. transform | lag 3, 60 neighbours, kappa 0.03, top 8 piles; no surrogate filter (it changes nothing: `results/so-surrogates.txt`) | 2026-12-29 | `results/so-flow-tune.txt`, `notes/history/results-rematch-2026-12-16.md` |
| 5 | TISEAN `upo` | step 10, m 5, v 0.1 (best of the tuning grid); build pinned at 9677d01 | 2026-12-29 | `results/upo-tune.txt`; `notebooks/tisean_upo.ipynb` |
| 6 | SINDy | polynomial degree 3, STLSQ threshold 0.01, alpha 0.05, derivative window 5, 40 Newton starts, >= 3 votes, merge 0.2 | 2026-12-28 | `results/sindy_tune.txt`; `notebooks/fitted_models.ipynb` 1 |
| 7 | RKNet | stride 5, width 32, 150 epochs (steadiest of the 12-setting grid: 41 / 39 / 20 % at 0 / 1 / 3 % noise) | 2026-12-28 | `results/rknet_tune.txt`; `fitted_models` 2 |
| 8 | Kobayashi reservoir | N 2000, rho 0.99, leak 0.3, ridge 0.002; input (state, state 0.15 turn back), input scale from (0.03, 0.1, 0.3, 1) by valid time on the last 20 %; training noise 1 % of std on the driving inputs, targets clean (free run SINDy 14 % -> 56 % on clean records). Readouts: **pieces** (LQN on 25-sample pieces of driven one-step predictions) and **free run SINDy** (SINDy as 6 on a 300-turn free run). The reservoir's own fixed points ('exact', 2-3 %) are reported as a negative result | 2026-12-28 | `bench/estimators/reservoir.py`; `results/reservoir_check.txt`, `results/reservoir_trainnoise.txt`; `fitted_models` 3 |
| 10 | DynaMix, slow points | stride 4, context 2000, eigenvalue rule 'observed', threshold 0.2, gate noise off; every setting scored 0 % in development | 2026-12-29 | `bench/estimators/dynamix.py`; `results/dynamix_tune.txt`; `pretrained_models` 1 |
| 11 | DynaMix forecast | 300-turn free run from 2000 points of context; read by LQN as 2 | 2026-12-26 (design: report both the model and its forecast) | `results/dynamix_trajectory_check.txt` |
| 12 | DynaMix short forecasts | pieces of 1 turn (25 samples) from 2000 points of context; read by LQN | 2026-12-29 | `results/short_forecast_check.txt` |
| 13 | Panda forecast | panda-72M, 512 points of context, 300-turn forecast; read by LQN as 2. Collapse reported: median end 0.92 std from the nearest fixed point (seeded rerun 2026-12-30) | 2026-12-29 | `results/panda_trajectory_check.txt` |
| 14 | Panda short forecasts | pieces of 0.4 turn (10 samples) from 512 points of context; read by LQN | 2026-12-29 | `results/short_forecast_check.txt` |
| 15 | Restarts | for each patch-detector candidate on the true record, up to 60 closest passes; start 12 samples before closest approach, keep 25 samples; sources: true record, DynaMix, Panda, reservoir. Helps a little in development (true record 51 -> 56 %) | 2026-12-29 | `bench/restart_check.py`; `results/restart_check.txt`; `pretrained_models` 7 |

**Pretrained models** use fixed external code and weights, fetched by `bench/ext/fetch.sh` and checked by `bench/pinned.py`:

- DynaMix-python at 39cc555 with `dynamix-3d-alrnn-v1.0` (Hugging Face `DurstewitzLab/dynamix`, revision 32f5adb); context 2000 points.
- Panda (github.com/abao1999/panda) at c229e7c with `GilpinLab/panda-72M` (Hugging Face revision 7c6e971); context 512 points; runs in its own environment (`~/ext/panda/.venv`, from its `uv.lock`). Records are always made by the main environment.
- Each model gets its own published preprocessing and nothing of ours: DynaMix `forecast(..., preprocessing_method='pos_embedding', standardize=True)`; Panda `PatchTSTPipeline.predict` (`sliding_context=True` for the long forecast), on the record in its own units.
- Every forecast is seeded (`bench/pinned.py`, SEED 0), so reruns are repeatable.

## 3. Shared analysis steps

| Step | Settings | Decision | Code and evidence |
|---|---|---|---|
| Where to look: patch detector | k 480, Gaussian weights, local quadratic, derivative window 5 (at 25 samples a turn), Theiler gap 7, settle 'hover', 40 starts, >= 3 votes | 2026-12-16 | `bench/scan.py` `find_candidates`; `notebooks/patch_detector.ipynb` |
| Neighbourhood size: the k rule | target radius 0.75 + 400 sigma (std units), k from the grid, capped at a fifth of the record | 2026-12-21 | `bench/krule.py`; `results/k_rule*.csv` |
| Confidence per eigenvalue | scatter + bias + neighbourhood parts, widened by 1.5 (with the k rule) | 2026-12-21 | `bench/confidence.py`; `notebooks/confidence.ipynb` |
| One signal only: delay embedding | m = 3, lag 0.25 tau0 (first autocorrelation minimum) | 2026-12-26 | `bench/embed_rule.py`; `results/embed_rule.txt` |
| "Not our case" check | steady / trending / periodic thresholds | 2026-12-18 | `bench/scan.py` `record_check`; `bench/not_our_case.py` |

## 4. Scoring

| Rule | Definition | Code |
|---|---|---|
| Found | a candidate within 0.2 std of the true fixed point | `bench/scoring.py`; `notebooks/scoring.ipynb` |
| Accurate | found, and every eigenvalue within 10 % | same |
| Ranges | by resampling whole systems | same |
| Failures | a method that crashes, returns NaN or infinite values, fails to converge, or whose model output blows up or collapses scores as **no candidates** for that record: every fixed point not found, no false points. Never dropped, never retried with other settings; counted and reported per method (written down 2026-12-29; what the code has always done) | `bench/scoring.py` `score_run` on an empty list; each check's `try`/`FAILED` lines |

## 5. Where each method runs

**Every method runs on every data set, in every form the data allow:** on the full state where it exists, and on one
signal (the first channel, through the embedding rule) everywhere. One-signal runs use each method's frozen settings,
nothing retuned. Only the wild data lack truth, so the one-signal question is scored on the simulated systems and the
boards, cut to one channel. Data sets: `data/DATASETS.md`.

Each cell: full state / one signal. ✓ all systems · ✓³ the 3-D systems only (development 55 of 59, held-out 30 of 31)
· ✓ᴸ only where the record is long enough (section 6) · – not run (reason below)

| Method | Development 59 (tuning) | Held-out 31 | New-parameter 90 | Jerk boards | Lorenz boards | Wild: 6 records |
|---|---|---|---|---|---|---|
| LQN (2) | ✓ / ✓³ | ✓ / ✓³ | ✓ / ✓³ | ✓ / ✓ | ✓ / ✓ | – / ✓ **signed predictions** |
| Straight-line fit (1) | ✓ / ✓³ | ✓ / ✓³ | ✓ / ✓³ | ✓ / ✓ | ✓ / ✓ | – / ✓ |
| So transform (3) | ✓ / ✓³ | ✓ / ✓³ | ✓ / ✓³ | ✓ / ✓ | ✓ / ✓ | – / ✓ |
| TISEAN `upo` (5) | – / ✓³ | – / ✓³ | – / ✓³ | – / ✓ | – / ✓ | – / ✓ |
| SINDy (6), RKNet (7), reservoir pieces and free run (8) | ✓³ / ✓³ | ✓³ / ✓³ | ✓³ / ✓³ | ✓ / ✓ | ✓ / ✓ | – / ✓ |
| DynaMix (10-12), Panda (13-14), restarts (15) | ✓³ / ✓³ | ✓³ / ✓³ | ✓³ / ✓³ | ✓ / ✓ | ✓ / ✓ | – / ✓ᴸ |

On the wild data LQN's predictions are the committed ones (`results/EXPECTED_RESULTS.md` section 3); every other method is reported as
a comparison.

**Not run, and why:**

| Not run | Why |
|---|---|
| Any method on the full state of the wild data | it does not exist: each wild record is one signal |
| `upo` (5) on the full state | it reads one signal by design (its own delay embedding, m 5) |
| One-signal runs on the non-3-D simulated systems (4 development, 1 held-out, and their new-parameter versions) | the embedding is 3-D and the truth pairing assumes 3 eigenvalues |
| Learned and pretrained methods (6-8, 10-15) on the non-3-D simulated systems, full state too | DynaMix is a 3-D model, and the learned-model comparison was tuned on the 3-D systems only |
| Pretrained methods (10-15) on a wild record shorter than their minimum length | the model cannot be given its frozen context; reported as "not run (record too short)", never as "no candidates", so it cannot count as a correct decline on a no-way record |

## 6. Wild data: time scale and minimum record lengths

- **The rule.** Every setting is stated in samples at the simulated records' sampling: 100 samples a turn, 25 after stride 4. A wild record has no stated turn, so it is measured on the record: one turn = 2 tau0 (first autocorrelation minimum), the relation on the development systems (median tau0 50 samples at 100 a turn, quartiles 42-61; `results/embed_rule.csv`). The record is resampled to 100 samples a turn (`scipy.signal.resample_poly`) and every method runs exactly as on the simulated records.
- **Tested on coarse sampling** (the laser has about 8 samples a turn): 55 development systems at 8 / 12 / 16 / 100 samples a period (`bench/coarse_check.py`, `results/coarse_check.txt`).
  - The rule recovers the turn (median tau0 4 samples at 8 a period).
  - One-signal LQN loses little: every eigenvalue within 10 % on 8 / 3 % of systems at 8 a period against 13 / 3 % at 100 (0 / 1 % noise), ranges overlapping.
  - The two wild checks, paired on the true points found at both rates (about 45-60 points per comparison), pass 20 % at 8 a period against 45 % at 100 with the rule (difference 90 % CI -40 to -11 points, bootstrap over systems), but 24 % against 30 % in the native run without resampling (`results/wild_checks.txt`; CI -22 to +9). Resampling to exactly 100 a turn raises the full-rate pass rate (factors 0.14-6.25 across systems), so against the rates the wild predictions were set with, coarse sampling costs no detectable pass rate. False passes stay at most 0.04 per record.
- **Minimum lengths**, in turns of the resampled record: DynaMix (10-12) 81 (2000 points of context at 25 a turn, plus one 1-turn piece); Panda (13-14) 21 (512 points, plus one piece); restarts (15) as their source model.
- **Recorded, so the decision is mechanical:** tau0, the turn and every not-run cell are written to the results.
- **Expected from the physics alone** (not from the data): ENSO (about 900 months, a 2-7 year cycle) and sunspots (about 3,300 months, an 11-year cycle) are too short for DynaMix; the other records are long enough.

**Development results on one signal**, so the scale of the one-signal scores is known in advance (within 10 %, 0 / 1 % noise):

- LQN 12 / 3 %, SINDy 10 / 9 %, RKNet 17 / 9 %, reservoir pieces 7 / 5 %, free run SINDy 10 / 9 % (`results/embed_models_check.txt`).
- DynaMix short forecasts (12): 2 / 1 % on the embedding, 0 / 0 % reading the signal through its own preprocessing, against 12 / 13 % on the full state (seeded rerun 2026-12-30; `bench/embed_dynamix_check.py`, `results/embed_dynamix_check.txt`, `results/embed_dynamix_raw_check.txt`).
- Straight-line fit, So, Panda and restarts were not run on one signal in development; they run at their frozen settings.

## 7. Decisions: dropped, and not run

| Method | Decision | Why |
|---|---|---|
| 4. So to locate, LQN to measure | dropped, 2026-12-29 | no gain over LQN alone on development data; reported as tried (`bench/so_plus_lqn.py`) |
| 9. Reservoir denoising, then LQN | dropped, 2026-12-28 | already covered: readout 'pieces' (8a) is LQN on reservoir-cleaned data |
| Koopman / DMD | not run | near a fixed point it reduces to a local linear fit of the flow, which methods 1 and 2 already do |
| Neural ODEs in general | not run, 2026-12-21 | the Kevrekidis network (7) is the one representative |
| Further pretrained models | not run, 2026-12-28 | two (DynaMix, Panda), read three ways each; scope closed |
