# Data sets frozen for rev 1 (`v1.0.0`)

Part of `PROTOCOL.md` and signed with it: which records are scored, how they are made or fetched, and how they are split. Three kinds, from exact to unknown: simulated systems, open-hardware circuits, and wild records.

## Simulated systems (truth exact, from the equations)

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

## Circuit boards (truth from each board's own key)

Two open-hardware chaotic circuits, jerk and Lorenz, two boards each. The key is fitted from the board's own records by the board repo at its `v1.0.0` tag; hardware, firmware, capture, rig and key rules are in `data/HARDWARE.md`.


- Scored records: sessions taken after the freeze under `data/HARDWARE.md` 3 only. Firmware filter: jerk `fw` 0.3, Lorenz `fw` 0.2 (from each record's `meta`); a record with any other version, or missing channels, is excluded and counted.
- Split: rep 0 of each setting is the jerk key record, reps 1-4 are scored; Lorenz is keyed from its calibration (`fit_cal.py`).
- Excluded: all bring-up records (2026-12-27/28, `data/HARDWARE.md` rule 5.4).
- Two sessions per board on different days (agreed 2026-12-29), so day-to-day drift is measured, not assumed; drift within a session: `data/HARDWARE.md` 7.
- Manifest: before scoring, `bench/make_manifest.py` writes every record taken on or after the freeze (by default the time the annotated `v1.0.0` tag was made, not the time of the commit it points to; the script stops if there is no such tag yet). No scored session is recorded before the tag exists to `data/bench/MANIFEST.csv`, with its path, board, session, setting, rep, firmware, use (key / scored / cal / diagnostic / excluded, with the reason) and SHA-256. The manifest is committed before any method is run on those records, and `--check` confirms that the files still match it. The session is the ID `capture.py` writes into each record (added 2026-12-29); a record without one is grouped by time, a gap of more than 30 minutes starting a new session. The nightly sync already checks every file's SHA-256 against pi5.

## Wild data (no truth)

 six records, Santa Fe laser A, human ECG (MIT-BIH NSR 16265), ENSO (Nino 3.4), monthly sunspots (SILSO), Central Park daily maximum temperature (GHCN-Daily USW00094728) and the 10-year Treasury yield (FRED DGS10), as in `data/wild/README.md` and `data/wild/fetch.py`, checked against `data/wild/SHA256SUMS`. Opened only after `notes/wild-predictions.md` is signed and tagged `v1.0.0`. A candidate counts only if it passes both checks of `bench/wild_checks.py` (beats 19 of 20 IAAFT surrogates; the two halves of the record agree within 0.3 std with the same stability type; Marty, 2026-12-26). Time scale and minimum record lengths: `bench/FROZEN_METHODS.md` Table 3. The Bonn EEG is not part of `v1.0.0` unless it is downloaded, hashed and predicted before the tag; otherwise it can come in a minor release (`v1.1.0`) with its own predictions signed before it is opened.
