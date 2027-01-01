# Frozen methods (DRAFT, 2026-12-28; to be signed by Marty with PROTOCOL.md on Jan 4)

Every method that will be scored on the held-out systems, the new-parameter systems, the two boards and the wild data,
with the settings it runs at. All settings were chosen on the 59 development systems only. After Marty signs this
file, nothing in it changes; the final runs use the commit named at the bottom.

Status: **FROZEN** (decided, date and who), **PROPOSED** (a development result points to it; Marty decides),
**OPEN** (not decided yet), **NOT TUNED** (the tuning run has not been done).

## At a glance (Marty, 2026-12-30)

The 13 methods that are run, from the Methods table below (dropped: 4 and 9). Every method reads a time series; the
split that matters is **full state** (all three channels: simulated systems and both boards) against **one signal**
(the first channel through the embedding rule: every data set, and all the wild data has). Full state shows what a
method can do at best; the gap to one signal is what a single measurement costs.

### Table 1: what each method is

| # | Method | Fitted to the record | Pretrained | Full state | One signal | Local / global | Read by | Tuned on development | Output | Role |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Straight-line local fit | ✓ | | ✓ | ✓ embedding | local | itself | no (LQN's shared steps) | point + eigenvalues | baseline |
| 2 | **LQN** | ✓ | | ✓ | ✓ embedding | local | itself | shared steps | point + eigenvalues | **primary** |
| 3 | So et al. transform | ✓ | | ✓ | ✓ embedding | local | itself | ✓ | point + eigenvalues | comparison |
| 5 | TISEAN `upo` | ✓ | | | ✓ native | local | itself | ✓ | growth rate only | standard tool |
| 6 | SINDy | ✓ | | ✓ | ✓ embedding | global | itself | ✓ | point + eigenvalues | comparison |
| 7 | Kevrekidis network (RKNet) | ✓ | | ✓ | ✓ embedding | global | itself | ✓ | point + eigenvalues | comparison |
| 8a | Kobayashi reservoir, pieces | ✓ | | ✓ | ✓ embedding | global | **LQN** | ✓ | point + eigenvalues | comparison |
| 8b | Kobayashi reservoir, free run | ✓ | | ✓ | ✓ embedding | global | **SINDy** | ✓ | point + eigenvalues | comparison |
| 10 | DynaMix, slow points | | ✓ | ✓ | ✓ embedding | global | itself | ✓ | point + eigenvalues | negative result |
| 11 | DynaMix forecast | | ✓ | ✓ | ✓ embedding | global | **LQN** | design only | point + eigenvalues | comparison |
| 12 | DynaMix short forecasts | | ✓ | ✓ | ✓ embedding | global | **LQN** | ✓ | point + eigenvalues | comparison |
| 13 | Panda forecast | | ✓ | ✓ | ✓ embedding | global | **LQN** | ✓ | point + eigenvalues | comparison; collapse reported |
| 14 | Panda short forecasts | | ✓ | ✓ | ✓ embedding | global | **LQN** | ✓ | point + eigenvalues | comparison |
| 15 | Restarts | sources of both kinds (true record, reservoir; DynaMix, Panda) | | ✓ | ✓ embedding | – | **LQN** | ✓ | point + eigenvalues | secondary |

### Table 2: methods against data sets

**Every method runs on every data set, in every form the data allow** (Marty, 2026-12-30): on the full state where it
exists, and on one signal (the first channel, through the frozen embedding rule) everywhere. Only the wild data lack
truth, so the one-signal question is scored on the simulated systems and the boards, cut to one channel.

Each cell: full state / one signal. ✓ all systems · ✓³ the 3-D systems only (development 55 of 59, held-out 30 of 31)
· – not run (reason in Table 3)

| Method | Development 59 (tuning) | Held-out 31 | New-parameter 90 | Jerk boards | Lorenz boards | Wild: 6 records |
|---|---|---|---|---|---|---|
| LQN (2) | ✓ / ✓³ | ✓ / ✓³ | ✓ / ✓³ | ✓ / ✓ | ✓ / ✓ | – / ✓ **signed predictions** |
| Straight-line fit (1) | ✓ / ✓³ | ✓ / ✓³ | ✓ / ✓³ | ✓ / ✓ | ✓ / ✓ | – / ✓ |
| So transform (3) | ✓ / ✓³ | ✓ / ✓³ | ✓ / ✓³ | ✓ / ✓ | ✓ / ✓ | – / ✓ |
| TISEAN `upo` (5) | – / ✓³ | – / ✓³ | – / ✓³ | – / ✓ | – / ✓ | – / ✓ |
| SINDy (6), RKNet (7), reservoir pieces and free run (8) | ✓³ / ✓³ | ✓³ / ✓³ | ✓³ / ✓³ | ✓ / ✓ | ✓ / ✓ | – / ✓ |
| DynaMix (10-12), Panda (13-14), restarts (15) | ✓³ / ✓³ | ✓³ / ✓³ | ✓³ / ✓³ | ✓ / ✓ | ✓ / ✓ | – / ✓ᴸ |

Wild records (PROTOCOL.md section 2): Santa Fe laser A, ECG, ENSO, sunspots, Central Park daily maximum temperature,
10-year Treasury yield. ✓ᴸ: only where the record is long enough (minimum record lengths, below).

Signed predictions on the wild data are LQN's only (`notes/wild-predictions.md`); every other method there is reported
as a comparison. One-signal runs use each method's frozen settings, nothing retuned for one signal.

### Table 3: what is not run, and why

| Not run | Why |
|---|---|
| Any method on the full state of the wild data | it does not exist: each wild record is one signal |
| `upo` (5) on the full state | it reads one signal by design (its own delay embedding, m 5) |
| One-signal runs on the non-3-D simulated systems (4 development, 1 held-out, and their new-parameter versions) | the frozen embedding is 3-D and the truth pairing assumes 3 eigenvalues (PROTOCOL.md) |
| Learned and pretrained methods (6-8, 10-15) on the non-3-D simulated systems, full state too | DynaMix is a 3-D model, and the learned-model comparison was tuned on the 3-D systems only (PROTOCOL.md) |
| Pretrained methods (10-15) on a wild record shorter than their minimum length | the model cannot be given its frozen context; reported as "not run (record too short)", never as "no candidates", so it cannot count as a correct decline on a no-way record |

**Time scale and minimum record lengths on wild data (review of 2026-12-30; Marty, 2026-12-30).** Every frozen setting is
stated in samples at the simulated records' sampling (100 samples a turn, the pipeline working at 25 a turn after stride 4).
A wild record has no stated turn, so it is measured on the record itself: one turn = 2 tau0 (first autocorrelation minimum),
the relation on the development systems (median tau0 50 samples at 100 a turn, quartiles 42-61;
`results/embed_rule.csv`). The record is then resampled to 100 samples a turn (polyphase, `scipy.signal.resample_poly`)
and every method runs exactly as on the simulated records. Tested on coarsely sampled development records (the laser has
about 8 samples a turn; `bench/coarse_check.py`, `results/coarse_check.txt`, 55 systems sampled at 8 / 12 / 16 / 100 a
period): the rule recovers the turn (median tau0 4 samples at 8 a period), and one-signal LQN loses little (every
eigenvalue within 10 %: 8 / 3 % at 8 a period against 13 / 3 % at 100, 0 / 1 % noise, ranges overlapping); the two wild
checks, paired on the true points found at both rates, pass 20 % at 8 a period against 45 % at 100 with the rule
(difference 90 % CI -40 to -11 points, bootstrap over systems) but 24 % against 30 % in the native run without resampling
(`results/wild_checks.txt`; CI -22 to +9): resampling to exactly 100 a turn raises the full-rate pass rate (factors 0.14-6.25
across systems), so against the rates the wild predictions were set with, coarse sampling costs no detectable pass rate.
About 45-60 points per comparison. False passes stay at most 0.04 per record. Minimum lengths, in turns of the resampled record: DynaMix
(10-12) 81 (2000 points of context at 25 a turn, plus one 1-turn piece); Panda (13-14) 21 (512 points, plus one piece);
restarts (15) as their source model. tau0, the turn and every not-run cell are written to the results, so the decision is
mechanical and checkable. Expected from the physics priors alone (not from the data): ENSO (about 900 months, a 2-7 year
cycle) and sunspots (about 3,300 months, an 11-year cycle) are too short for DynaMix; the other records are long enough.

Tested on one signal in development, so what to expect: LQN, SINDy, RKNet and the reservoir readouts within 10 % on
3-17 % of systems (`results/embed_models_check.txt`); DynaMix short forecasts (12) 2 % / 1 % on the frozen embedding and
0 % / 0 % reading the signal through its own preprocessing, against 12 % / 13 % on the full state (forecasts seeded,
`bench/pinned.py` SEED 0; rerun 2026-12-30)
(`bench/embed_dynamix_check.py`; `results/embed_dynamix_check.txt`, `results/embed_dynamix_raw_check.txt`). Straight-line
fit, So, Panda and restarts were not run on one signal in development; they run at their frozen settings.

## Shared steps (used by several methods)

| Step | Settings | Status | Evidence |
|---|---|---|---|
| Where to look: patch detector | k 480, Gaussian weights, local quadratic, derivative window 5 (at 25 samples a turn), Theiler gap 7, settle 'hover', 40 starts, >= 3 votes | FROZEN (used in every check since 2026-12-16) | `bench/scan.py` `find_candidates`; `notebooks/patch_detector.ipynb` |
| Neighbourhood size: the k rule | target radius 0.75 + 400 sigma (std units), k from the grid, capped at a fifth of the record | FROZEN (2026-12-21) | `bench/krule.py`; `results/k_rule*.csv` |
| Confidence per eigenvalue | scatter + neighbourhood parts, widened by 1.5 | FROZEN (2026-12-21) | `bench/confidence.py`; `notebooks/confidence.ipynb` |
| One signal only: delay embedding | m = 3, lag 0.25 tau0 (first autocorrelation minimum) | FROZEN (Marty, 2026-12-26) | `bench/embed_rule.py`; `results/embed_rule.txt` |
| "Not our case" check | steady / trending / periodic thresholds | FROZEN (2026-12-18) | `bench/scan.py` `record_check`; `bench/not_our_case.py` |
| Scoring | found = within 0.2 std; all eigenvalues within 10 %; ranges by resampling whole systems | FROZEN | `bench/scoring.py`; `notebooks/scoring.ipynb` |
| Failures | a method that crashes, returns NaN or infinite values, fails to converge, or whose model output blows up or collapses scores as **no candidates** for that record: every fixed point not found, no false points. Never dropped, never retried with other settings; the failure is counted and reported per method | FROZEN (written down 2026-12-29; what the code has always done) | `bench/scoring.py` `score_run` on an empty list; each check's `try`/`FAILED` lines |

## Methods

| # | Method | Sees | Settings | Status | Evidence |
|---|---|---|---|---|---|
| 1 | Straight-line local fit (baseline) | full state | local affine fit at the k rule | FROZEN (Marty, 2026-12-29): LQN's shared steps with a straight-line fit; no tuning of its own | `bench/estimators/local.py` (fit 'ols') |
| 2 | **LQN** (local quadratic) | full state; one signal via the embedding rule | shared steps above | FROZEN; on the wild data, the primary method (the one in the signed predictions) | `bench/lqn.py` (the one implementation every script calls); `notebooks/lqn_step_by_step.ipynb` |
| 3 | So et al. transform | full state | lag 3, 60 neighbours, kappa 0.03, top 8 piles (used in the 2026-12-16 rematch); no surrogate filter (it changes nothing: `results/so-surrogates.txt`) | FROZEN (Marty, 2026-12-29) | `results/so-flow-tune.txt`, `notes/history/results-rematch-2026-12-16.md` |
| 4 | So to locate, LQN to measure | full state | So as in 3, then LQN at the pile | DROPPED (Marty, 2026-12-29): reported as tried on development data, no gain over LQN alone | `bench/so_plus_lqn.py` |
| 5 | TISEAN `upo` | one signal | step 10, m 5, v 0.1 (best of `results/upo-tune.txt`); build pinned at 9677d01 | FROZEN (Marty, 2026-12-29) | `results/upo-tune.txt`; `notebooks/tisean_upo.ipynb` |
| 6 | **SINDy** | full state | polynomial degree 3, STLSQ threshold 0.01, alpha 0.05, derivative window 5, 40 Newton starts, >= 3 votes, merge 0.2 | FROZEN (Marty, 2026-12-28) | `results/sindy_tune.txt`; `notebooks/models_review.ipynb` 6 |
| 7 | Kevrekidis network (RKNet) | full state | stride 5, width 32, 150 epochs (steadiest of the 12-setting grid: 41 / 39 / 20 % at 0 / 1 / 3 % noise) | FROZEN (Marty, 2026-12-28) | `results/rknet_tune.txt`; `models_review` 9 |
| 8 | Kobayashi reservoir, read by LQN or SINDy | full state | N 2000, rho 0.99, leak 0.3, ridge 0.002, input (state, state 0.15 turn back), input scale from (0.03, 0.1, 0.3, 1) by valid time on the last 20 %. Training noise 1 % of std on the driving inputs (targets clean). Readouts: **pieces** (LQN on 25-sample pieces of driven one-step predictions) and **free run SINDy** (SINDy as 6 on a 300-turn free run); the reservoir's own fixed points ('exact', 2-3 %) reported as a negative result | FROZEN: readouts 'pieces' and 'free run SINDy' (Marty, 2026-12-28); training noise 1 % frozen (Marty, 2026-12-28; `results/reservoir_trainnoise.txt`: free run SINDy 14 % -> 56 % on clean records) | `bench/estimators/reservoir.py`; `results/reservoir_check.txt`; `models_review` 10 |
| 9 | Reservoir denoising, then LQN | full state | | DROPPED (Marty, 2026-12-28): covered by 8, whose 'pieces' readout is reservoir-cleaned data read by LQN | |
| 10 | DynaMix, slow points | full state | stride 4, context 2000, eigenvalue rule 'observed', threshold 0.2, gate noise off | FROZEN (Marty, 2026-12-29); reported as a negative result (all settings score 0 %) | `results/dynamix_tune.txt`; `models_review` 1 |
| 11 | DynaMix forecast, read by LQN | full state | 300-turn free run from 2000 points of context; LQN as 2 | FROZEN in design (Marty, 2026-12-26, "report both") | `results/dynamix_trajectory_check.txt` |
| 12 | DynaMix short forecasts, read by LQN | full state | pieces of 1 turn (25 samples), 2000 points of context | FROZEN (Marty, 2026-12-29) | `results/short_forecast_check.txt` |
| 13 | Panda forecast, read by LQN | full state | panda-72M, 512 points of context, 300-turn forecast; LQN as 2 | FROZEN (Marty, 2026-12-29); the forecast's collapse is reported (median end 0.92 std from the nearest fixed point, seeded rerun 2026-12-30) | `results/panda_trajectory_check.txt` |
| 14 | Panda short forecasts, read by LQN | full state | pieces of 0.4 turn (10 samples), 512 points of context | FROZEN (Marty, 2026-12-29) | `results/short_forecast_check.txt` |
| 15 | Restarts, read by LQN | full state | for each patch-detector candidate on the true record, up to 60 closest passes; start 12 samples before closest approach, keep 25 samples; sources: true record, DynaMix, Panda, reservoir | FROZEN (Marty, 2026-12-29): a secondary readout, reported as helping a little (true record 51 -> 56 %) | `bench/restart_check.py`; `results/restart_check.txt`; `models_review` 11 |

**Wild data** (decision 9, Marty, 2026-12-29; widened 2026-12-30): every method runs on the wild records through the frozen embedding rule, at its frozen settings (Table 2). LQN (2) is the primary method and the only one with signed predictions; the others are reported as a comparison. Development checks on one signal: `results/embed_models_check.txt` (LQN 12 / 3 %, SINDy 10 / 9 %, RKNet 17 / 9 %, reservoir pieces 7 / 5 %, free run SINDy 10 / 9 % within 10 % at 0 / 1 % noise) and `results/embed_dynamix_check.txt` (DynaMix short forecasts 2 / 1 %). Time scale and minimum record lengths: Table 3.

Pretrained models use fixed external code and weights: DynaMix-python at 39cc555 with `dynamix-3d-alrnn-v1.0`
(Hugging Face `DurstewitzLab/dynamix` at revision 32f5adb);
Panda (github.com/abao1999/panda) at c229e7c with `GilpinLab/panda-72M` (Hugging Face revision 7c6e971). Each model gets its own published preprocessing and nothing of ours: DynaMix `forecast(..., preprocessing_method='pos_embedding', standardize=True)`; Panda `PatchTSTPipeline.predict` (`sliding_context=True` for the long forecast), on the record in its own units. Context lengths are each model's: 2000 points for DynaMix, 512 for Panda. Panda runs in its own environment
(`~/ext/panda/.venv`, from its `uv.lock`); records are always made by the main environment.

## Not run, and why (one line each in the paper)

- **Koopman / DMD.** Near a fixed point it reduces to a local linear fit of the flow, which methods 1 and 2 already do.
- **Neural ODEs in general.** The Kevrekidis network (7) is the one representative (Marty, 2026-12-21).
- **Reservoir denoising, then LQN (9).** Dropped: the frozen reservoir readout 'pieces' already is LQN on reservoir-cleaned data (Marty, 2026-12-28).
- **Further pretrained models.** Two (DynaMix, Panda), read three ways each; scope closed (Marty, 2026-12-28).

## Signed

Commit: (filled in on Jan 4)
Signed: (Marty, Jan 4)
