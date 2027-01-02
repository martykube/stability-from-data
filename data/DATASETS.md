# Data sets

Here are the collections of data we use to evaluate the methods:
- which systems the records come from, and the true answer for each;
- simulated records: the code and seeds that regenerate them;
- circuit recordings: the manifest, with a checksum per record;
- public records: their sources and checksums;
- the split between tuning and scoring.

We also group the data sets a second way, by how much we know about the answer. The spectrum builds up to the real
challenge, the wild records, where nobody knows the answer. Each kind answers a different question:

| Kind | True answer | What it tests |
|---|---|---|
| Simulated systems | exact, from the equations | how well each method does, across many systems and noise levels, with nothing uncertain but the method |
| Circuit boards | fitted from each board's own recordings, with an uncertainty | the same, on real measurements: real noise, real drift, a real instrument |
| Wild records | unknown | whether a method finds anything it can defend on data nobody designed; predictions are written before the records are opened |

The sections below follow the same order for each kind: the systems, the true answer, the records, and the split.

## 1. Simulated systems

The chain of evidence: [`dysts`](https://github.com/williamgilpin/dysts) (pinned at version 1.0 in `requirements.lock`)
supplies each system as differential equations with its published parameters. We download that code, not data or
answers. Our code then uses the same equations two ways: it solves them for the fixed points and their eigenvalues (the
true answer), and it integrates them to make the records a method sees. A method's answer from a record is checked
against the fixed points solved from the equations that made it.

**Systems.** The chaotic flows of `dysts` 1.0. Systems with 1 to 8 fixed points, all hyperbolic,
are in; of those, every saddle or saddle-focus that the attractor comes within 0.5 std of is a benchmark point
(`bench/truth/select.py`). That gives the benchmark set: 90 systems, 144 fixed points, of which 21 are saddles and 123 saddle-foci
(`bench/truth/benchmark_set.csv`).

**True answer.** Solved from the equations, so exact to machine precision: for each system,
`bench/truth/dysts_fixed_points.py` runs a root finder from many starts (on the attractor, across its bounding box,
and at the origin), polishes each root with Newton's method, removes duplicates, and takes the eigenvalues of the
Jacobian there (the system's analytic Jacobian where `dysts` supplies a correct one, finite differences otherwise). It
also records how close the attractor comes to each point. The result is committed as
`bench/truth/dysts_fixed_points.json`.

**Records: the code and seeds that regenerate them.** `bench/protocol.py` `observe` integrates each system's
equations (LSODA, tolerances 1e-10, from a seeded starting point; the first 20 periods are dropped) and samples it at 100 samples a period for 400 periods, with noise of 0, 1 or 3 % of each coordinate's std. Development
used seed 3; the scored runs use seeds 11, 12 and 13 (three records per system and noise level), fixed 2026-12-29,
before any scored record existed. The code and seeds define the records, so they are regenerated, not stored.

**Split between tuning and scoring.**

| Set | Systems / fixed points | Use |
|---|---|---|
| Development (`bench/truth/split.csv`, split 2026-12-15) | 59 / 92; 3-D: 55 / 86 | all design and tuning |
| Held out | 31 / 52; 3-D: 30 / 50 | scored once, after the freeze (`SFD_FINAL=1`) |
| New parameters (`bench/truth/fresh_params.py`) | all 90 at new parameter values | scored once, after the freeze; truth computed after the freeze |

- The development / held-out split is by system, stratified by the kind of vector field, with a fixed seed
  (`bench/truth/make_split.py`); it is never regenerated.
- New parameters: each nonzero parameter is multiplied by an independent draw from U(0.9, 1.1), with a fixed seed;
  the first of up to 20 draws whose trajectory stays bounded and keeps moving is kept. That rule looks at the
  trajectory only, never at fixed points or any method; the inclusion rule above is then applied unchanged.
- Known limit: the held-out systems were seen by sweeps 1-3, before the split, and those sweeps led to the quadratic
  fit. The split protects every later choice; the new-parameter systems are the cleaner test
  (`notes/evaluation-plan.md`).
- Which methods see which systems: LQN and the classical methods are scored on all; the learned and pretrained models
  and the one-signal runs use the 3-D systems (the pretrained models and the embedding are 3-D; `bench/METHODS.md`
  section 5).

## 2. Circuit boards

The chain of evidence: each circuit is built from parts whose values fix its equations. The board records its own
state variables; its board repository fits the circuit's equations to those recordings, giving the true answer with an
uncertainty; and a method's answer from a later recording of the same board is checked against it. Design, firmware,
capture tools and the fits live in the board repositories, [chaotic-jerk-circuit](https://github.com/martykube/chaotic-jerk-circuit)
and [chaotic-lorenz-circuit](https://github.com/martykube/chaotic-lorenz-circuit), pinned at their `v1.0.0` tags.

**Systems.** Two open-hardware chaotic circuits, jerk and Lorenz, two boards of each. Hardware, firmware, capture and
rig: `data/HARDWARE.md`.

**True answer.** Fitted from each board's own recordings, with an uncertainty, by its board repository at the
`v1.0.0` tag: `bench/fit_eq.py` in chaotic-jerk-circuit, `bench/fit_cal.py` in chaotic-lorenz-circuit (key rules:
`data/HARDWARE.md` 5). For the jerk boards, rep 0 of each setting is the key record; the Lorenz boards are keyed from
their calibration. How good the board answers are, per board type:
- **Jerk:** good to 1 % (a bound, not a measurement). The measured spread is about ten times smaller: on the bring-up
  records, the key from rep 0 and the mean of reps 1-4 agree within 0.11 % in every eigenvalue (`data/HARDWARE.md` 7).
- **Lorenz:** each board's repeated calibrations agree within 0.3 %. How close a calibration comes to the true answer is
  known only from simulation: the growth rate within 0.009 (about 10 % of its size) and the other eigenvalues within
  0.4 % (the board repository's `notebooks/MATH.md` section 4). Both boards also show C+ growing faster than C-
  (about 0.090 against 0.077), where the design makes them equal. In the circuit model, a single 5 mV multiplier
  offset splits them by that much and in that direction (the board repository's `notebooks/math.ipynb`), so the gap
  may be real and correctly measured; that is not yet confirmed. **Bound (stated 2027-01-02, conservative):** growth
  rate within 0.016 (about 20 %), the simulated calibration error (0.009) plus half the C+ / C- gap (0.0065) in case
  the gap is an artefact; other eigenvalues within 1 %. Checking the fitted offsets against the gap may tighten it
  before `v1.0.0`; it cannot loosen it.

**Records: the manifest, with a checksum per record.** Recordings are made once and kept, not regenerated.

- No scored session is recorded before the `v1.0.0` tag exists. Before scoring, `bench/make_manifest.py` writes every
  record taken on or after the freeze to `data/bench/MANIFEST.csv`: path, board, session, setting, rep, firmware, use
  (key / scored / cal / diagnostic / excluded, with the reason) and SHA-256. The freeze is the time the annotated
  `v1.0.0` tag was made, not the time of the commit it points to; the script stops if there is no such tag.
- The manifest is committed before any method runs on those records, and `--check` confirms the files still match it.
  The nightly sync also checks every file's SHA-256 against the capture Pi. The recordings are deposited on Zenodo
  at the release of the scored run (section 5).
- Sessions: the session is the ID `capture.py` writes into each record; a record without one is grouped by time, a gap
  of more than 30 minutes starting a new session.
- Firmware filter: jerk `fw` 0.3, Lorenz `fw` 0.2, from each record's `meta`; a record with any other version, or with
  missing channels, is excluded and counted.

**Split between tuning and scoring.** Nothing recorded on the boards tunes a method: every method was tuned on the
simulated development systems.

- Scored: sessions taken after the freeze under the capture protocol (`data/HARDWARE.md` 3); for the jerk boards, reps
  1-4 of each setting (rep 0 is the key).
- Excluded: all bring-up records (2026-12-27/28, `data/HARDWARE.md` rule 3).
- Two sessions per board, on different days, so day-to-day drift is measured, not assumed; drift within a session:
  `data/HARDWARE.md` 7.

## 3. Wild records

**Systems.** Seven real records, from an easy case to hard ones:

| Record | What it is | Source |
|---|---|---|
| Santa Fe laser A | far-infrared NH3 laser intensity | Santa Fe Time Series Competition |
| ECG | human heart, MIT-BIH Normal Sinus Rhythm record 16265 | PhysioNet |
| ENSO | monthly Niño 3.4 sea-surface temperature | NOAA Climate Prediction Center |
| Sunspots | monthly mean total sunspot number | SILSO, Royal Observatory of Belgium |
| Central Park temperature | daily maximum, GHCN-Daily USW00094728 | NOAA NCEI |
| 10-year Treasury yield | daily, FRED DGS10 | Federal Reserve Board H.15, via FRED |
| Bonn EEG, sets A and E | 100 segments each: healthy volunteers eyes open (A), during seizures (E) | Andrzejak et al. 2001, via the UPF Barcelona nonlinear time series group (downloaded by hand) |

**True answer.** None. Instead, predictions are written and signed before the records are opened
(`results/EXPECTED_RESULTS.md` section 3), and a candidate counts only if it passes both checks of `bench/wild_checks.py`: it beats
19 of 20 IAAFT surrogates, and the two halves of the record agree on it within 0.3 std with the same stability type
(2026-12-26).

**Records: their sources and checksums.** Files, sources, retrieval dates and licences are in `data/wild/README.md`;
`data/wild/fetch.py` fetches each from its pinned source and checks it against `data/wild/SHA256SUMS`. Time scale and
minimum record lengths: `bench/METHODS.md` section 6.

**Split between tuning and scoring.** All scored, none used for tuning; the records stay unopened until the
predictions are signed and tagged `v1.0.0`.

## 4. How scores are broken down

Every score is also reported by system family (the `dysts` classes, and exactly quadratic against not) and, for the
boards, board by board, so no aggregate can rest on one family or one board. Pretrained models' scores (methods 10-15)
are reported in three columns, never blended: systems in the model's training corpus, the same systems at unseen
parameters, and systems out of corpus, by `bench/truth/pretrained_corpus.csv`, committed before the freeze ("unknown"
where it cannot be verified).

## 5. Data not in this repository

| Data | Why not in git | How a reader gets it |
|---|---|---|
| Circuit recordings (all boards, all sessions; about 340 MB so far) | too large, and recorded rather than generated | deposited on Zenodo with a DOI at the release of the scored run, so every release with results can be reproduced; each scored file matches its SHA-256 row in `data/bench/MANIFEST.csv`; bring-up and diagnostic records are in the same deposit, labelled by their use in the manifest. DOI: PENDING (written here at that release) |
| Simulated records | defined by code and seeds | regenerated by `bench/protocol.py` (section 1) |
| Model forecasts (`results/*_cache/`) | regenerable, 40-100 MB each | rerun the check scripts; every forecast is seeded and the caches are stamped with the pins that made them (`bench/pinned.py`, `PINS.json`) |
| Santa Fe laser A | fetch-only by choice | `data/wild/fetch.py --fetch`, checked against `data/wild/SHA256SUMS`; the other five wild records are committed |

