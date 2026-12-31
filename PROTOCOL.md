# PROTOCOL: what is frozen for paper 1 (draft 2026-12-28; frozen Mon 2027-01-04)

This file is the freeze record: hardware, software, datasets, expected results, and the rules for what happens after the freeze.

Status: **DRAFT until Jan 4.** Items marked PENDING must be filled in before the freeze. After Jan 4 nothing here changes; a change after the freeze is a deviation, logged at the bottom with its date and reason.

# Hardware

## 1. Boards (rev 1, as built, warts and all)

| Board | Design rev (tag) | ID on board | Pico 2 H unique ID | Assembled |
|---|---|---|---|---|
| Jerk 0006 | v1.1 (`board-v1.1`, e9c7cbf) | JLC serial 0006 (break-off rail; written on the board) | 6E09C25917FF1EBB | 2026-12-27 |
| Jerk 0004 | v1.1 (`board-v1.1`) | JLC serial 0004 | 4042B6AD1089F13F | 2026-12-27 |
| Lorenz 1 | v1.0 (`board-v1.0`, 5fb50b6) | hand label "1" (no JLC serial) | 84ABE3331AAC251C | 2026-12-27 |
| Lorenz 2 | v1.0 (`board-v1.0`) | hand label "2" | 624207E29EA7BC65 | 2026-12-28 |

The tags match what JLCPCB built: no file under `jlcpcb/` changed after either order. Picos sit in socket strips; J1 debug header fitted. Hand-soldered by Marty; bring-up notes in each board's `LOG.md` (`bench-data/<circuit>/board<N>/LOG.md`, kept and synced with the records, not in git).

Rails measured at J1 with a DMM (pin 10 = GND):

| Board | VREF | + rail | − rail |
|---|---|---|---|
| Jerk 0006 | 2.50 | +5VA 5.02 | −3.91 |
| Jerk 0004 | 2.5 | 5.0 | −3.8 |
| Lorenz 1 | 2.5 | +12 (U5 raw +16) | −12 (U5 raw −16) |
| Lorenz 2 | 2.5 | +12 (+16) | −12 (−16) |

The jerk "−5V" net is −3.9 V by design (DESIGN.md, v1.1 sheet notes).

## 2. Firmware

| Board | Version | Source commit | .uf2 SHA-256 |
|---|---|---|---|
| Jerk (both) | 0.3 | chaotic-jerk-circuit 08ffc9e | 95e22d6982decedc4edec4fc72dd2eeca04978770c477d1ae625a1364dcd4bc3 |
| Lorenz (both) | 0.2 | chaotic-lorenz-circuit d28d7aa | 2f8afbf19bab99cfdbe3466af1ffbe874ce01096a7710f94bfedcbd64a826ba8 |

Built with Pico SDK 2.2.0 on beelink. Jerk 0.3 = the Lorenz switch-timestamp fix ported, and all six switch lines written on one clock edge; PC test (`bench/test_firmware.py`) all pass. Both jerk boards were reflashed to 0.3 on 2026-12-28 02:14 UTC; all jerk records before that are firmware 0.2 (the `fw` field in each record says which). PENDING: rebuild both images from the tagged commits and confirm the hashes match.

## 3. Capture software and protocol

Capture runs on pi5 from clones of the board repos. At 2026-12-28 the clones were at jerk 42b271d and Lorenz 9cfd406; `bench/` is identical at today's heads (jerk 08ffc9e, Lorenz 417bb64; last change to `bench/` 2026-12-16 in both). PENDING: tag `v1.0.0` in both repos and update the pi5 clones to that tag.

pi5: Raspberry Pi 5 8 GB, NVMe, Debian 12, kernel 6.12.119+rpt-rpi-2712, Python 3.11.2, numpy 1.24.2, pyserial 3.5. Boards on a powered Genesys USB 3.2 hub; each opened by its serial-number path (`/dev/serial/by-id/...<Pico ID>...`), so the port order does not matter.

Per board, one **session** = `capture.py session --board N --port <by-id path>`, run as a `systemd-run --user` unit:

| | Jerk | Lorenz |
|---|---|---|
| Calibration | 10 integrator ramps: AOFF + CAL, RST held, released 20 ms into a 150 ms record at 50 kS/s | hold-and-release, firmware sequence `CAL 3 360 60 5 80` (120 releases per signal; run 60 ms, freeze 5 ms, release 80 ms), 5 kS/s |
| Runs | 5 x 62 s at each of the 8 mux settings (sel 0-7), 5 kS/s, RST released 50 ms in | 5 x 62 s, 5 kS/s |
| Closing calibration | none | the same calibration again |
| Discard | first 2 s of every run (settling) | first 2 s |
| Length | about 42 min | about 15 min |

Warm-up: at least 10 minutes powered before a session (PENDING: confirm 10 is enough from the bring-up drift).

Rule for jerk boards: no long CAL holds. During CAL, YM reaches about 3.8 V, above U7's 3.3 V supply; the normal ramps (about 0.1 s each) are fine.

Data: `data/bench/board<N>/` in each repo's pi5 clone, one `.npz` per record with a JSON `meta` field (board, Pico ID, firmware, rates, switch events, notes). Nightly at 02:30, beelink pulls everything into `/data/marty/bench-data/{jerk,lorenz}/board<N>/` and checks every file's SHA-256 against pi5; the nightly backup copies it to OneDrive.

## 4. Rig and environment

- **Location from 2026-12-30 on (the farm location for scored sessions):** on the floor next to the soldering bench, on its own power strip (pi5 CanaKit 45 W USB-C supply and the ACASIS hub's supply only). The pi5 and both supplies are as far from the boards as the cables allow; each board is on a short (6 in) USB cable to the hub. pi5 on Wi-Fi.
- Why it moved: at the previous location (2026-12-28 to 2026-12-30, on the soldering bench next to the Fios router) the jerk X channel carried a ~2.9 kHz ripple below X = -2.15 V and the attractor was smaller; both are gone at every other spot tested (6, "Update 2026-12-30"). Bring-up before that (2026-12-27/28): Marty's desk.
- Check after any move or rig change: a 10 s sel 4 record at 50 kS/s on each jerk board, ripple below 5 mV rms while X < -2.15 V (`ripple.py`, kept with the diagnostics in beelink `/data/marty/bench-diagnostics/2026-12-29-ripple/`), plus a noise floor (`~/bench/noise_floor.py` on pi5).
- Noise floor at the floor location: 2026-12-30 03:50 UTC, about 35 min after power-up, integrators frozen, 10 s at 5 kS/s (`noise_floor.py`):

| Board | Frozen how | rms X / YM / Z (mV) | Mean X / YM / Z (mV) |
|---|---|---|---|
| Jerk 0006 | RST on | 0.31 / 0.34 / 0.47 | −48.0 / −46.8 / −49.1 |
| Jerk 0004 | RST on | 2.56 / 2.56 / 2.62 | −49.7 / −51.8 / −53.1 |
| Lorenz 1 | HOLD 7 | 2.28 / 2.86 / 1.82 | (held values) |
| Lorenz 2 | HOLD 7 | 0.61 / 0.80 / 1.02 | (held values) |

  Jerk 0004 is the exception: its noise is common to all three channels (correlation 0.99), mostly a ~4.9 Hz tone with ~15 Hz harmonics, so it comes from the ADC reference or ground (Pico 3V3, USB cable or hub port), not the circuit. It was there at the previous location too, smaller (1.0 mV). Still 0.26 % of the jerk signal's standard deviation; under rule 2 the board stays usable and the tone is reported. Next: swap 0004's cable and hub port. The Lorenz rms includes the hold drift (a few mV in 10 s).
- Noise floor at the previous location (soldering bench / Fios router), kept for the record, 2026-12-28 02:46 UTC, 11 min after power-up, integrators frozen, 10 s at 5 kS/s:

| Board | Frozen how | rms X / YM / Z (mV) | Mean X / YM / Z (mV) |
|---|---|---|---|
| Jerk 0006 | RST on (caps shorted, nodes at 0 V) | 1.08 / 1.09 / 1.13 | −48.9 / −48.0 / −49.5 |
| Jerk 0004 | RST on | 1.03 / 1.04 / 1.09 | −45.9 / −47.2 / −49.4 |
| Lorenz 1 | HOLD 7 (all three held) | 1.58 / 1.13 / 1.44 | (held values) |
| Lorenz 2 | HOLD 7 | 1.18 / 1.24 / 1.30 | (held values) |

  The jerk signals have a standard deviation of about 1 V, so the measurement noise is about 0.1 % of the signal. The Lorenz held values drift a few mV in 10 s (hold-switch leakage, expected).
- **Room temperature and humidity (planned rig change, declared before the freeze).** `capture.py` in both board repos reads a Sensirion SHT45 (I2C 0x44 on pi5's `/dev/i2c-1`; Pi pins 1 3V3, 3 SDA, 5 SCL, 6 GND; `bench/roomsensor.py`, no extra packages) at the end of every record and writes `room_temp_C`, `room_rh_pct` and `room_sensor` into its `meta`. If no sensor answers, the two readings are null, `room_sensor` says why, and the record is still valid: a missing sensor never stops a capture or voids a record. The sensor is expected Jan 5 (shipping slipped past the freeze); it is logged in every record from the first session after it is installed. Installing it means: enable I2C on pi5 (`dtparam=i2c_arm=on`, one reboot), wire it away from pi5's heat and near the boards, `python3 bench/roomsensor.py` shows a sane reading, then the ripple check and a noise floor (above) before the next scored session. Records taken before that carry nulls, and the paper says which sessions.

## 5. Jerk analysis rules

Why these rules exist: the jerk answer key comes from the circuit equation, so the data must be read in the same volts the equation uses, and anything the equation does not explain must be reported, not hidden.

1. **Answer key in raw ADC volts (changed 2026-12-28, replaces the offset correction).** The data are never corrected. The answer key is computed in the same raw ADC volts the methods see, the way the Lorenz calibration (`fit_cal.py`) already works: all three jerk equations, each with its own constant term, are fitted by least squares to each setting's **key record** (rep 0 of the session; reps 1-4 are scored; confirmed by Marty 2026-12-28), and the key is the fixed points and eigenvalues of the fitted equations (chaotic-jerk-circuit `bench/fit_eq.py key`). The channel offsets (about −47 mV at 0 V, seen in every calibration's RST segment) and any ADC scale error are absorbed into the key, so they cancel in scoring; eigenvalues are unaffected by either. First two boards, channel 0: x* = −1.068 / −1.067 V raw (jerk 0006, two sessions), −1.066 V (jerk 0004); eigenvalues within about 0.5 % of the design at every setting. The whole swing is used (Marty, 2026-12-30): the bottom of X (below −2.1 V), left out while it carried the old location's disturbance, is back in, since on the first clean session the fit is unchanged with it (6) and the key moves by at most 0.001 in the eigenvalues and 0.5 mV in x* (3 mV at sel 7's positive fixed point). `fit_eq.py` now fits all samples by default (`--xmin` keeps the old cut as an option).
2. **No masking, no filtering; the rig state goes with every record (rewritten 2026-12-30 for clean data).** The data stay as recorded: no samples dropped, no filters added. Scored records are taken at the farm location after the ripple check passes (4); every session's `LOG.md` and record `meta` say where and on which rig it ran. If a rig disturbance turns up anyway (like the 2.9 kHz X-bottom ripple at the old location, 6), the records are still usable: they are kept and scored as recorded, never cleaned after the fact, the disturbance and its size (rms, where in the swing) are reported as a deviation (12), and a clean repeat session is taken if time allows, with both reported. Every method's delay span (how far back in time one embedding vector reaches) is reported either way.
3. **What the jerk claim is (rewritten 2026-12-30).** On a clean rig the jerk boards follow their design equation over the whole swing, not only near the fixed point (6; to be confirmed by `fit_eq.py fit` on a session from the floor location). The X-bottom ripple and the smaller attractor in the 2026-12-27/30 records were a rig artifact of the old location (6, "Update 2026-12-30"), not the circuit; paper 1 says so in one line and gives the ripple check as part of the method. Any disturbance found later is reported the same way (rule 2).
4. **Bring-up data.** Records taken 2026-12-27/28 are bring-up data: they may be used to test the pipeline and to check the circuit (as in 6), never to tune a method. The scored records are taken after the freeze with this protocol.

## 6. Evidence: the jerk equation fitted from the board data (2026-12-28)

From the recordings themselves: smooth X, Y (= −YM), Z with a Savitzky-Golay filter, take dz/dt, and fit by least squares dz/dt = a·z + b·y + c·max(x − d, 0) + e·min(x − d, 0) + f, using samples with X above −2.1 V (the cut used for this table, 2026-12-28; since 2026-12-30 the key is fitted to the whole swing, `fit_eq.py`'s default, see the confirmation at the end of this section). In design units the ideal is a/b = A, c/b = 1, e/b = −1, f/b = −V0, d = 0. The two halves of |x| get separate coefficients so a bend in the wrong place would show.

| | Design | Jerk 0006 (sel 0, 1, 4, 5) | Jerk 0004 (sel 4) |
|---|---|---|---|
| Bend of \|x\| (d) | 0 | −0.050 V (= the ADC offset, rule 1) | −0.045 V |
| A | table value | +0.6 to +0.8 % | +0.6 % |
| \|x\|, positive half | 1 | 0.998 to 1.000 | 1.000 |
| \|x\|, negative half | 1 | 1.007 | 1.007 |
| V0 | 1.004 V | 1.022-1.023 V after the offset correction (1.005-1.009 V raw, where the Y and Z offsets leak into the constant) | 1.023 V corrected (1.009 raw) |
| 1/τ, each integrator (dx/dt vs y, dy/dt vs z, the b term) | equal | 211 /s each | 211-212 /s |
| Variance left unexplained | | 0.01 % | 0.04 % |

Repeat runs agree to ±0.001. With the bend fixed at 0 instead, the positive half came out 7-10 % strong; that was the offset, not the circuit. After subtracting the RST offsets (a check only; the key itself uses raw volts) the fitted bend is 0.000 to −0.005 V, as it should be. Script: chaotic-jerk-circuit `bench/fit_eq.py` (`offsets` and `fit`).

**V0 is 1.8 % high in ADC volts** (no longer affects scoring, since the key is in raw volts, rule 1; still worth one DMM reading to know whether it is the circuit or the ADC). Two explanations, not yet told apart: the circuit's V0 is high (but it is set by 0.1 % resistors and the 2.5 V reference, which read 2.50 V), or the ADC's scale is off by 1.8 % (the volts conversion assumes the ADC reference is exactly 3.3 V; on the Pico 2 it is the 3.3 V supply, typically within a few %). A uniform ADC scale error cancels in A, the |x| halves and the timing, so **the eigenvalues are unaffected**, but it scales the fixed point's position (x* = −V0). To settle it: measure the Pico's 3V3 pin (or ADC_VREF) with the DMM and scale the volts by 3.3 / reading.

**Not explained:** a simulation of the fitted equation swings 0.15-0.2 V wider than the boards at both ends (sel 4: fitted equation X −2.44 to +1.16 V; board, offset-corrected, about −2.27 to +0.96 V). Binned by X, every equation's residual is near zero except one: below X = −2.1 V the X integrator stops following dx/dt = y/τ (mean residual +0.09 to +0.15, against about 0.001 elsewhere). That is where the ripple starts. Ruled out: the −3.9 V rail (SPICE with the op-amps limited at −3.8 V: no change, no node goes below −2.5 V), ADC clipping (X stays well inside the range), and the RP2350 ADC-pin leakage erratum (the SDK's `adc_gpio_init` disables the pad's digital input). Next step: probe the X node and the ADC pin together with the DHO814 (ordered 2026-12-28). A cause found after the freeze is reported; it does not change the frozen rules.

Both jerk boards show the same thing (two-band attractor at sel 0-6, the ripple, the offset), so it belongs to the design, not to one assembly.

**Update 2026-12-30: the ripple was the location, not the design.** With the Rigol DHO804 on the beelink (2026-12-29), the X node (J1-1) and the ADC pin (Pico pin 31) were both smooth to the bottom of the swing, and a record on the beelink had 1.2 mV rms ripple. The same board on pi5 at the soldering bench had 74 mV at 2.9 kHz, through the hub or straight into pi5's USB3 port, with the attractor shrunk (X top +0.89 V against +1.16 V). With pi5 moved to the scope desk the ripple was gone on either USB-C supply (CanaKit or another), so it was neither pi5, its supply, the hub nor the firmware, but something at that spot (its outlet or strip, or nearby gear). At the floor location (4): jerk 0006 1.2 mV, jerk 0004 1.7 mV, X -2.54 to +1.15/+1.17 V raw, i.e. the full swing of the fitted equation above. Diagnostics: beelink `/data/marty/bench-diagnostics/2026-12-29-ripple/`; details in each board's `LOG.md`.

**Confirmed on the first clean session (jerk 0006, floor location, 2026-12-30 03:51 UTC, 50 records, 0 frames missing):** the X-integrator residual below X = -2.1 V is gone (-0.001 V in every X bin, against +0.07 to +0.14 V at the old location, same analysis, sel 4); X swings -2.48 to +1.18 V offset-corrected, matching the fitted equation's -2.44 to +1.16 V; `fit_eq.py fit` gives the same coefficients with or without the bottom of X (sel 4: A 0.628 vs 0.625 nominal, |x| halves 0.996 / 1.006, V0 1.023 V, 1/tau 211 /s, unexplained variance 8.4e-5 either way). So the "Not explained" swing deficit and residual above were the old location's disturbance. The two-band attractor at sel 0-6 is NOT settled: a first pass on the clean session finds a gap in the X maxima at sel 3 and 5 but mostly not at the others, and the old-location records are a poor comparison (ripple bumps at the bottom of X count as peaks). Needs a proper return-map check on clean data. Rules 2 and 3 (5) were rewritten for clean data (Marty, 2026-12-30: still before the freeze; boards usable with the disturbance or without). The bring-up records from the old location stay as they are.

## 7. Open before Jan 4

- [ ] Rebuild both firmware images from source and confirm the hashes (2).
- [ ] Tag `v1.0.0` in both board repos; update the pi5 clones (3).
- [x] Temperature and humidity logging code in `capture.py` (both board repos, `bench/roomsensor.py`); null-safe, tested without hardware (4).
- [ ] SHT45 installed on pi5 (expected Jan 5, after the freeze; declared as a planned rig change in 4).
- [x] Answer key and equation fit committed as chaotic-jerk-circuit `bench/fit_eq.py` (86314c4, e316868).
- [ ] Confirm the warm-up time (3).
- [ ] DMM the Pico 3V3 / ADC_VREF on each jerk board, to tell circuit from ADC for the 1.8 % V0 (6). Not needed for scoring.
- [x] Key record = rep 0 of each setting, reps 1-4 scored (rule 1; Marty 2026-12-28).
- [ ] Software (8): record the tag SHA; create the GitHub releases.
- [x] Datasets (9): seeds 11/12/13 and two sessions per board (2026-12-29); `bench/make_manifest.py` written (checked on the bring-up records with `--after 2026-12-27`).
- [ ] Expected results (11): Marty edits and signs.
- [ ] Marty signs off this file.

# Software

## 8. Methods and code

- **Methods:** `bench/FROZEN_METHODS.md` is part of this protocol: every method, its settings, the shared steps, the failure rule and the external pins. A method not listed there is not run on the scored data.
- **Code:** the commit tagged `v1.0.0` in stability-from-data (SHA written here on Jan 4: PENDING). The scored runs use that tag, or a later patch release `v1.0.N` made under the bug rule (12).
- **Versions** (semantic versioning, Marty, 2026-12-30): `v1.0.0` is the freeze, in all three repos; it includes the signed wild-data predictions. A **patch** (`v1.0.1`, ...) is a bug fix under 12. A **minor** release (`v1.1.0`) adds something that leaves every frozen result unchanged: a data set, a figure, a document. A **major** release (`v2.0.0`) changes a frozen method, setting or the scoring; under 12 that is only ever a labelled post-hoc analysis next to the v1 results, never a replacement. Hardware revisions keep their own tags (`board-v1.1` jerk, `board-v1.0` Lorenz).
- **Environment:** Python 3.12 with `requirements.txt` (exact versions, CPU torch); Panda in its own environment from its `uv.lock` at c229e7c. Pretrained weights at the Hugging Face revisions in `FROZEN_METHODS.md`. Records are made by the main environment only.
- **Boards:** firmware and capture code as in 2 and 3, under the same tag name in both board repos, with GitHub releases carrying the `.uf2` images and their SHA-256.
- **Archive (proposed):** a GitHub release of all three repos at the tag, archived with a DOI (Zenodo), so a reader can fetch exactly what ran.

# Datasets

## 9. What is scored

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

**Boards** (truth from each board's own key, sections 5 and 6):

- Scored records: sessions taken after the freeze under section 3 only. Firmware filter: jerk `fw` 0.3, Lorenz `fw` 0.2 (from each record's `meta`); a record with any other version, or missing channels, is excluded and counted.
- Split: rep 0 of each setting is the jerk key record, reps 1-4 are scored; Lorenz is keyed from its calibration (`fit_cal.py`).
- Excluded: all bring-up records (2026-12-27/28, rule 5.4).
- Two sessions per board on different days (agreed 2026-12-29), so day-to-day drift is measured, not assumed.
- Manifest: before scoring, `bench/make_manifest.py` writes every record taken on or after 2027-01-04 to `data/bench/MANIFEST.csv`, with its path, board, session, setting, rep, firmware, use (key / scored / cal / diagnostic / excluded, with the reason) and SHA-256. The manifest is committed before any method is run on those records, and `--check` confirms that the files still match it. The session is the ID `capture.py` writes into each record (added 2026-12-29); a record without one is grouped by time, a gap of more than 30 minutes starting a new session. The nightly sync already checks every file's SHA-256 against pi5.

**Wild data** (no truth): six records, Santa Fe laser A, human ECG (MIT-BIH NSR 16265), ENSO (Nino 3.4), monthly sunspots (SILSO), Central Park daily maximum temperature (GHCN-Daily USW00094728) and the 10-year Treasury yield (FRED DGS10), as in `data/wild/README.md` and `data/wild/fetch.py`, checked against `data/wild/SHA256SUMS`. Opened only after `notes/wild-predictions.md` is signed and tagged `v1.0.0`. A candidate counts only if it passes both checks of `bench/wild_checks.py` (beats 19 of 20 IAAFT surrogates; the two halves of the record agree within 0.3 std with the same stability type; Marty, 2026-12-26). Time scale and minimum record lengths: `bench/FROZEN_METHODS.md` Table 3. The Bonn EEG is not part of `v1.0.0` unless it is downloaded, hashed and predicted before the tag; otherwise it can come in a minor release (`v1.1.0`) with its own predictions signed before it is opened.

## 10. Jerk: drift without a closing calibration

The jerk session has no closing calibration (long CAL holds are not allowed on these boards, section 3). Drift is handled by the key: each setting's key record is rep 0 of the same session, taken minutes before reps 1-4, so slow drift between sessions cancels. What is left, drift within a session, is measured: the key is also fitted on every scored rep (a check, never used for scoring) and the spread across reps 0-4 is reported per setting. Bring-up check (2026-12-29, `bench/jerk_key_check.py`, both jerk boards, all 8 settings, firmware 0.2 bring-up records): the key from rep 0 and the mean of reps 1-4 agree within 0.11 % in every eigenvalue (16 board-settings); the two halves of one record agree within 0.05 %; the fit is well conditioned (column-scaled condition number 7-36, highest at sel 7). So rep 0 is a sound key, and within-session drift is about 0.1 % at most.

# Expected results

## 11. Written before any scored record exists (DRAFT by Claude, for Marty to edit and sign)

Each is stated so the scored run can prove it wrong. P is the stated probability; ranges are the development 90 % ranges (`notebooks/models_review.ipynb`).

**Simulated, held-out and new-parameter systems:**
- S1. LQN (full state) all-eigenvalues-within-10 % falls inside its development range: 41-62 % at 0 % noise, 34-57 % at 1 %. *P = 0.7*
- S2. At 1 % noise the order is SINDy, then the reservoir (free run SINDy) and LQN together, then RKNet, then the pretrained models. *P = 0.5*
- S3. DynaMix and Panda score at most 15 % on every readout. *P = 0.85*
- S4. Every method scores lower from one signal (delay embedding) than from the full state. *P = 0.9*
- S5. Scores on the new-parameter systems are within the held-out systems' ranges. *P = 0.7*

**Boards:**
- B1. (Rewritten 2026-12-30: the ripple was a rig artifact, rule 3.) On clean records, global fits (SINDy, RKNet, reservoir) do as well on jerk as on the simulated jerk-like systems at matched noise. *P = 0.5* (Marty to set)
- B2. The two boards of each design agree within their resampling ranges. *P = 0.7*
- B3. LQN finds x* within 0.2 std on every jerk setting, from the full state. *P = 0.6*

**Wild data:** `notes/wild-predictions.md` (signed separately).

# After the freeze

## 12. Bugs, deviations and diagnostics

The rule that keeps this honest: **the protocol can be corrected, but not tuned.** A change is a bug fix only if the code does not do what this protocol and `FROZEN_METHODS.md` say it does. A change because a result looks bad, or because a better setting is found, is not a bug fix.

- **Bug fix:** fix it, tag the next patch release (`v1.0.1`, `v1.0.2`, ...), log it below (date, what was wrong, what changed, which results it touches), and rerun everything it touches. Both the old and the new numbers are reported. If the held-out or new-parameter systems were already scored, they are rescored once with the fix, and the paper says so.
- **Method change** (anything that is not a bug): allowed only as an extra, labelled post-hoc analysis, reported next to the frozen result and never replacing it.
- **Test for which is which:** would we make this change if the result had come out the way we hoped? If not, it is a bug fix; if only because of the result, it is a method change.
- **Crash or failure on a scored record:** scored by the failure rule in `FROZEN_METHODS.md` (no candidates), counted and reported; not retried with other settings.
- **Diagnostics (allowed, noted in the board's `LOG.md` beside its records, not a deviation):** DMM readings and scope probing between sessions, reading records and metadata, the nightly sync and backup.
- **Deviations (logged below with date and reason):** reflashing, re-seating a Pico or board, moving or changing boards, cables, hub, power or location, probing during a scored session, any change to capture code, rerunning a held-out score, opening wild data before the predictions are signed.

## Deviations after the freeze

(none yet)
