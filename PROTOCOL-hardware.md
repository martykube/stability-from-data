# PROTOCOL, hardware: the boards frozen for rev 1 (`v1.0.0`)

Part of `PROTOCOL.md` and signed with it: the circuit boards, their firmware, capture, rig, and the rules for their answer keys. The boards are one data set of the benchmark (`PROTOCOL.md` 2); this page holds their detail, the chain of custody for the circuit records. Staged to move to the board repositories (and a hardware paper of their own) after rev 1. Status, freeze and deviations as in `PROTOCOL.md`.

## 1. Boards (rev 1)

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
2. **No masking, no filtering; the rig state goes with every record (rewritten 2026-12-30 for clean data).** The data stay as recorded: no samples dropped, no filters added. Scored records are taken at the farm location after the ripple check passes (4); every session's `LOG.md` and record `meta` say where and on which rig it ran. If a rig disturbance turns up anyway (like the 2.9 kHz X-bottom ripple at the old location, 6), the records are still usable: they are kept and scored as recorded, never cleaned after the fact, the disturbance and its size (rms, where in the swing) are reported as a deviation (PROTOCOL.md 4), and a clean repeat session is taken if time allows, with both reported. Every method's delay span (how far back in time one embedding vector reaches) is reported either way.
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

## 7. Jerk: drift without a closing calibration

The jerk session has no closing calibration (long CAL holds are not allowed on these boards, section 3). Drift is handled by the key: each setting's key record is rep 0 of the same session, taken minutes before reps 1-4, so slow drift between sessions cancels. What is left, drift within a session, is measured: the key is also fitted on every scored rep (a check, never used for scoring) and the spread across reps 0-4 is reported per setting. Bring-up check (2026-12-29, `bench/jerk_key_check.py`, both jerk boards, all 8 settings, firmware 0.2 bring-up records): the key from rep 0 and the mean of reps 1-4 agree within 0.11 % in every eigenvalue (16 board-settings); the two halves of one record agree within 0.05 %; the fit is well conditioned (column-scaled condition number 7-36, highest at sel 7). So rep 0 is a sound key, and within-session drift is about 0.1 % at most.

## 8. Open before the freeze (hardware)

- [ ] Rebuild both firmware images from source and confirm the hashes (2).
- [ ] Tag `v1.0.0` in both board repos; update the pi5 clones (3).
- [x] Temperature and humidity logging code in `capture.py` (both board repos, `bench/roomsensor.py`); null-safe, tested without hardware (4).
- [ ] SHT45 installed on pi5 (expected Jan 5, after the freeze; declared as a planned rig change in 4).
- [x] Answer key and equation fit committed as chaotic-jerk-circuit `bench/fit_eq.py` (86314c4, e316868).
- [ ] Confirm the warm-up time (3).
- [ ] DMM the Pico 3V3 / ADC_VREF on each jerk board, to tell circuit from ADC for the 1.8 % V0 (6). Not needed for scoring.
- [x] Key record = rep 0 of each setting, reps 1-4 scored (rule 1; Marty 2026-12-28).
