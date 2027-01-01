# PROTOCOL: what is frozen for rev 1 (`v1.0.0`)

The project runs in four steps: **prepare** (build the boards, write and tune the methods on development data, write down the predictions), **freeze** (tag `v1.0.0`: this file, the methods, the settings and the signed predictions), **execute** (take the scored records and run the frozen methods on them once), and **publish** (report every result, good or bad). The freeze is the milestone captured here as PROTOCOL.md. Changes after it follow the rules in 4: a bug fix is a patch release, and a change to a method is a new major version (`v2`), reported next to rev 1, never in place of it. This file is the freeze record, the decisions made before the experimental plan is executed: the methods and models we selected, how we examine and benchmark them, on which data sets, what we expect, and the rules.

Status: **DRAFT until the freeze** (first draft 2026-12-28). The freeze date and the tag's SHA are written here when it happens (1). Items marked PENDING must be filled in before then. After the freeze nothing here changes; a change is a deviation, logged at the bottom with its date and reason.

Sections: 1 methods and models, and how they are run and scored (the full list with settings is `bench/FROZEN_METHODS.md`); 2 data sets (the circuit boards are one of them; their hardware detail is frozen in `PROTOCOL-hardware.md`, signed with this file); 3 expected results; 4 rules after the freeze; 5 what is still open.

# Methods and models

## 1. Methods, models and code

- **Methods:** `bench/FROZEN_METHODS.md` is part of this protocol: every method, its settings, the shared steps, the failure rule and the external pins. A method not listed there is not run on the scored data.
- **Code:** the commit tagged `v1.0.0` in stability-from-data (freeze date and SHA written here at the tag: PENDING). The scored runs use that tag, or a later patch release `v1.0.N` made under the bug rule (4).
- **Versions** (semantic versioning, Marty, 2026-12-30): `v1.0.0` is the freeze, in all three repos; it includes the signed wild-data predictions. A **patch** (`v1.0.1`, ...) is a bug fix under 4. A **minor** release (`v1.1.0`) adds something that leaves every frozen result unchanged: a data set, a figure, a document. A **major** release (`v2.0.0`) changes a frozen method, setting or the scoring; under 4 that is only ever a labelled post-hoc analysis next to the v1 results, never a replacement. Hardware revisions keep their own tags (`board-v1.1` jerk, `board-v1.0` Lorenz).
- **Environment:** Python 3.12 with `requirements.txt` (exact versions, CPU torch); Panda in its own environment from its `uv.lock` at c229e7c. Pretrained weights at the Hugging Face revisions in `FROZEN_METHODS.md`. Records are made by the main environment only.
- **Boards:** firmware, capture code and the answer-key fits (`bench/fit_eq.py` jerk, `bench/fit_cal.py` Lorenz, each explained in its repo's `notebooks/`) as in `PROTOCOL-hardware.md` 2, 3 and 5, under the same tag name in both board repos, with GitHub releases carrying the `.uf2` images and their SHA-256.
- **Archive (proposed):** a GitHub release of all three repos at the tag, archived with a DOI (Zenodo), so a reader can fetch exactly what ran.

# Datasets

## 2. What is scored

**Simulated systems** (truth exact, from the equations):

| Set | Systems / fixed points | Use |
|---|---|---|
| Benchmark set (`bench/truth/benchmark_set.csv`) | 90 / 144 | rule in the draft, 4.1 |
| Development (`bench/truth/split.csv`, split 2026-12-15) | 59 / 92; 3-D: 55 / 86 | all design and tuning |
| Held out | 31 / 52; 3-D: 30 / 50 | scored once, after the freeze (`SFD_FINAL=1`) |
| New parameters (`bench/truth/fresh_params.py`) | all 90 at new parameter values (each x U(0.9, 1.1), fixed seed) | scored once, after the freeze; truth computed after the freeze |

- Known limit: the held-out systems were seen by sweeps 1-3 (before the split), which led to the quadratic fit. The split protects every later choice; the new-parameter systems are the cleaner test (`notes/evaluation-plan.md`).
- **Reported splits (review of 2026-12-30):** every score is also reported by system family (the dysts classes, and
  exactly quadratic against not) and, for the boards, board by board, so no aggregate can rest on one family or one board.
  Pretrained scores (10-15) are reported in three columns, never blended: in the model's training corpus, the same system
  at unseen parameters, out of corpus, by `bench/truth/pretrained_corpus.csv`, committed before the freeze ("unknown"
  where it cannot be verified).
- The learned-model and delay-embedding comparisons use the 3-D systems (the pretrained model and the frozen embedding are 3-D); LQN and the classical methods are scored on all.
- Records: dysts 1.0 through `bench/protocol.py` `observe`, 100 samples a period, 400 periods, noise 0 / 1 / 3 %. Development used seed 3; the scored runs use new seeds 11, 12 and 13 (three records per system and noise level), fixed 2026-12-29, before any scored record exists.

**Boards** (truth from each board's own key, `PROTOCOL-hardware.md` 5 and 6; hardware, firmware, capture and rig in the same file):

- Scored records: sessions taken after the freeze under `PROTOCOL-hardware.md` 3 only. Firmware filter: jerk `fw` 0.3, Lorenz `fw` 0.2 (from each record's `meta`); a record with any other version, or missing channels, is excluded and counted.
- Split: rep 0 of each setting is the jerk key record, reps 1-4 are scored; Lorenz is keyed from its calibration (`fit_cal.py`).
- Excluded: all bring-up records (2026-12-27/28, `PROTOCOL-hardware.md` rule 5.4).
- Two sessions per board on different days (agreed 2026-12-29), so day-to-day drift is measured, not assumed; drift within a session: `PROTOCOL-hardware.md` 7.
- Manifest: before scoring, `bench/make_manifest.py` writes every record taken on or after the freeze (by default the time the annotated `v1.0.0` tag was made, not the time of the commit it points to; the script stops if there is no such tag yet). No scored session is recorded before the tag exists to `data/bench/MANIFEST.csv`, with its path, board, session, setting, rep, firmware, use (key / scored / cal / diagnostic / excluded, with the reason) and SHA-256. The manifest is committed before any method is run on those records, and `--check` confirms that the files still match it. The session is the ID `capture.py` writes into each record (added 2026-12-29); a record without one is grouped by time, a gap of more than 30 minutes starting a new session. The nightly sync already checks every file's SHA-256 against pi5.

**Wild data** (no truth): six records, Santa Fe laser A, human ECG (MIT-BIH NSR 16265), ENSO (Nino 3.4), monthly sunspots (SILSO), Central Park daily maximum temperature (GHCN-Daily USW00094728) and the 10-year Treasury yield (FRED DGS10), as in `data/wild/README.md` and `data/wild/fetch.py`, checked against `data/wild/SHA256SUMS`. Opened only after `notes/wild-predictions.md` is signed and tagged `v1.0.0`. A candidate counts only if it passes both checks of `bench/wild_checks.py` (beats 19 of 20 IAAFT surrogates; the two halves of the record agree within 0.3 std with the same stability type; Marty, 2026-12-26). Time scale and minimum record lengths: `bench/FROZEN_METHODS.md` Table 3. The Bonn EEG is not part of `v1.0.0` unless it is downloaded, hashed and predicted before the tag; otherwise it can come in a minor release (`v1.1.0`) with its own predictions signed before it is opened.

# Expected results

## 3. Written before any scored record exists (DRAFT by Claude, for Marty to edit and sign)

Each is stated so the scored run can prove it wrong. P is the stated probability; ranges are the development 90 % ranges (`notebooks/models_review.ipynb`).

**Simulated, held-out and new-parameter systems:**
- S1. LQN (full state) all-eigenvalues-within-10 % falls inside its development range: 41-62 % at 0 % noise, 34-57 % at 1 %. *P = 0.7*
- S2. At 1 % noise the order is SINDy, then the reservoir (free run SINDy) and LQN together, then RKNet, then the pretrained models. *P = 0.5*
- S3. DynaMix and Panda score at most 15 % on every readout. *P = 0.85*
- S4. Every method scores lower from one signal (delay embedding) than from the full state. *P = 0.9*
- S5. Scores on the new-parameter systems are within the held-out systems' ranges. *P = 0.7*

**Boards:**
- B1. (Rewritten 2026-12-30: the ripple was a rig artifact, `PROTOCOL-hardware.md` rule 3.) On clean records, global fits (SINDy, RKNet, reservoir) do as well on jerk as on the simulated jerk-like systems at matched noise. *P = 0.5* (Marty to set)
- B2. The two boards of each design agree within their resampling ranges. *P = 0.7*
- B3. LQN finds x* within 0.2 std on every jerk setting, from the full state. *P = 0.6*

**Wild data:** `notes/wild-predictions.md` (signed separately).

# Rules after the freeze

## 4. Bugs, deviations and diagnostics

The rule that keeps this honest: **the protocol can be corrected, but not tuned.** A change is a bug fix only if the code does not do what this protocol and `FROZEN_METHODS.md` say it does. A change because a result looks bad, or because a better setting is found, is not a bug fix.

- **Bug fix:** fix it, tag the next patch release (`v1.0.1`, `v1.0.2`, ...), log it below (date, what was wrong, what changed, which results it touches), and rerun everything it touches. Both the old and the new numbers are reported. If the held-out or new-parameter systems were already scored, they are rescored once with the fix, and the paper says so.
- **Method change** (anything that is not a bug): allowed only as an extra, labelled post-hoc analysis, reported next to the frozen result and never replacing it.
- **Test for which is which:** would we make this change if the result had come out the way we hoped? If not, it is a bug fix; if only because of the result, it is a method change.
- **Crash or failure on a scored record:** scored by the failure rule in `FROZEN_METHODS.md` (no candidates), counted and reported; not retried with other settings.
- **Diagnostics (allowed, noted in the board's `LOG.md` beside its records, not a deviation):** DMM readings and scope probing between sessions, reading records and metadata, the nightly sync and backup.
- **Deviations (logged below with date and reason):** reflashing, re-seating a Pico or board, moving or changing boards, cables, hub, power or location, probing during a scored session, any change to capture code, rerunning a held-out score, opening wild data before the predictions are signed.

# Open before the freeze

## 5. Still to do

- [ ] Software (1): record the tag SHA; create the GitHub releases.
- [x] Datasets (2): seeds 11/12/13 and two sessions per board (2026-12-29); `bench/make_manifest.py` written (checked on the bring-up records with `--after 2026-12-27`).
- [ ] Expected results (3): Marty edits and signs.
- [ ] Marty signs off this file and `PROTOCOL-hardware.md`.
- [ ] Hardware items: `PROTOCOL-hardware.md` 8.

## Deviations after the freeze

(none yet)
