# PROTOCOL: what is frozen for rev 1 (`v1.0.0`)

The project runs in four steps: 
- **prepare** (build the boards, write and tune the methods on development data, write down the predictions), 
- **freeze** (tag `v1.0.0`: this file, the methods, the settings and the signed predictions), 
- **execute** (take the scored records and run the frozen methods on them once), and 
- **publish** (report every result, good or bad).

The freeze is the milestone captured here as PROTOCOL.md. Changes after it follow the rules (2): a bug fix is a patch release, and a change to a method is a new major version (`v2`), reported next to rev 1, never in place of it. This file is the freeze record, the decisions made before the experimental plan is executed: the methods and models we selected, how we examine and benchmark them, on which data sets, what we expect, and the rules.

Status: **DRAFT until the freeze** (first draft 2026-12-28). The freeze date and the tag's SHA are written here when it happens (1). Items marked PENDING must be filled in before then. After the freeze nothing here changes; a change is a deviation, logged at the bottom with its date and reason.

## What is frozen, and where

| Part | File | What it fixes |
|---|---|---|
| Methods and models | [`bench/METHODS.md`](bench/METHODS.md) | every method and model, its settings, the shared steps, how each is run and scored, the failure rule, the external pins |
| Data sets | [`data/DATASETS.md`](data/DATASETS.md) | which records are scored: simulated systems (splits, seeds, noise), circuit boards (sessions, manifest), wild records (sources, hashes) |
| Expected results | [`results/EXPECTED_RESULTS.md`](results/EXPECTED_RESULTS.md) | predictions with probabilities, each stated so the scored run can prove it wrong, the wild records included; the reasoning behind the wild priors in [`notes/wild-predictions.md`](notes/wild-predictions.md) |
| Code and versions | this file, [1](#1-code-versions-and-environment) | the tag that runs, version numbers, environment, archive |
| Rules | this file, [2](#2-rules-bugs-deviations-and-diagnostics) | what may change after the freeze, and how |
| Circuit hardware | [`data/HARDWARE.md`](data/HARDWARE.md) | boards, firmware, capture, rig, key rules (detail behind the circuit data set) |

All of these are signed together and frozen by the one tag.

# Code and versions

## 1. Code, versions and environment

- **Methods:** a method not listed in `bench/METHODS.md` is not run on the scored data.
- **Code:** the commit tagged `v1.0.0` in stability-from-data (freeze date and SHA written here at the tag: PENDING). The scored runs use that tag, or a later patch release `v1.0.N` made under the bug rule (2).
- **Versions** (semantic versioning): `v1.0.0` is the freeze, in all three repos; it includes the signed wild-data predictions.
  - **Patch** (`v1.0.1`, ...): a bug fix under 2.
  - **Minor** (`v1.1.0`): adds something that leaves every frozen result unchanged: a data set, a figure, a document.
  - The paper is written after the scored run, on a branch, and released as a minor version, with `paper/REPRODUCE.md`; it cites the tag whose run produced its numbers. A new paper version is a non-breaking enhancement, not a bug fix.
  - **Major** (`v2.0.0`): changes a frozen method, setting or the scoring; under 2 that is only ever a labelled post-hoc analysis next to the v1 results, never a replacement.
  - Hardware revisions keep their own tags (`board-v1.1` jerk, `board-v1.0` Lorenz).
- **Environment:** Python 3.12 with `requirements.txt` (exact versions, CPU torch); Panda in its own environment from its `uv.lock` at c229e7c. Pretrained weights at the Hugging Face revisions in `bench/METHODS.md`. Records are made by the main environment only.
- **Boards:** firmware, capture code and the answer-key fits (`bench/fit_eq.py` jerk, `bench/fit_cal.py` Lorenz, each explained in its repo's `notebooks/`) as in `data/HARDWARE.md` 2, 3 and 5, under the same tag name in both board repos, with GitHub releases carrying the `.uf2` images and their SHA-256.
- **Archive (approved 2027-01-01):** a GitHub release of all three repos at the tag, archived with a DOI (Zenodo), so a reader can fetch exactly what ran.

# Rules after the freeze

## 2. Rules: bugs, deviations and diagnostics

The rule that keeps this honest: **the protocol can be corrected, but not tuned.** A change is a bug fix only if the code does not do what this protocol and `bench/METHODS.md` say it does. A change because a result looks bad, or because a better setting is found, is not a bug fix.

- **Bug fix:** fix it, tag the next patch release (`v1.0.1`, `v1.0.2`, ...), log it below (date, what was wrong, what changed, which results it touches), and rerun everything it touches. Both the old and the new numbers are reported. If the held-out or new-parameter systems were already scored, they are rescored once with the fix, and the paper says so.
- **Method change** (anything that is not a bug): allowed only as an extra, labelled post-hoc analysis, reported next to the frozen result and never replacing it.
- **Test for which is which:** would we make this change if the result had come out the way we hoped? If not, it is a bug fix; if only because of the result, it is a method change.
- **Crash or failure on a scored record:** scored by the failure rule in `bench/METHODS.md` (no candidates), counted and reported; not retried with other settings.
- **Diagnostics (allowed, noted in the board's `LOG.md` beside its records, not a deviation):** DMM readings and scope probing between sessions, reading records and metadata, the nightly sync and backup.
- **Deviations (logged below with date and reason):** reflashing, re-seating a Pico or board, moving or changing boards, cables, hub, power or location, probing during a scored session, any change to capture code, rerunning a held-out score, opening wild data before the predictions are signed.

# Open before the freeze

## 3. Still to do

- [ ] Code (1): record the tag SHA; create the GitHub releases.
- [x] Data sets (`data/DATASETS.md`): seeds 11/12/13 and two sessions per board (2026-12-29); `bench/make_manifest.py` written (checked on the bring-up records with `--after 2026-12-27`).
- [x] Data sets: the Lorenz board bound stated conservatively (2027-01-02, `data/DATASETS.md` section 2): growth rate within 0.016, other eigenvalues within 1 %. Optional before `v1.0.0`: the offset check, which may tighten it.
- [x] Expected results (`results/EXPECTED_RESULTS.md`): probabilities accepted 2027-01-01. Laser prior: the sister laser's values stand, the 1994 Hübner et al. chapter not found (2027-01-02, `notes/wild-predictions.md` section 1). Record choices confirmed 2027-01-02 (ECG lead 1, hour 2; ENSO anomaly column; sunspot column 4; GHCN TMAX and its flag rule; Treasury level, not daily change; Bonn sets A and E, segment by segment).
- [ ] Freeze and commit, `bench/METHODS.md`, `data/DATASETS.md`, `results/EXPECTED_RESULTS.md` and `data/HARDWARE.md`.
- [ ] Hardware items: `data/HARDWARE.md` 8.

## Deviations after the freeze

(none yet)
