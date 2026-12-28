# PROTOCOL: what is frozen for paper 1 (draft 2026-12-28; frozen Mon 2027-01-04)

This file is the freeze record. Hardware first (below); the software and dataset sections get added before Jan 4.

Status: **DRAFT until Jan 4.** Items marked PENDING must be filled in before the freeze. After Jan 4 nothing here changes; a change after the freeze is a deviation, logged at the bottom with its date and reason.

# Hardware

## 1. Boards (rev 1, as built, warts and all)

| Board | Design rev (tag) | ID on board | Pico 2 H unique ID | Assembled |
|---|---|---|---|---|
| Jerk 0006 | v1.1 (`board-v1.1`, e9c7cbf) | JLC serial 0006 (break-off rail; written on the board) | 6E09C25917FF1EBB | 2026-12-27 |
| Jerk 0004 | v1.1 (`board-v1.1`) | JLC serial 0004 | 4042B6AD1089F13F | 2026-12-27 |
| Lorenz 1 | v1.0 (`board-v1.0`, 5fb50b6) | hand label "1" (no JLC serial) | 84ABE3331AAC251C | 2026-12-27 |
| Lorenz 2 | v1.0 (`board-v1.0`) | hand label "2" | 624207E29EA7BC65 | 2026-12-28 |

The tags match what JLCPCB built: no file under `jlcpcb/` changed after either order. Picos sit in socket strips; J1 debug header fitted. Hand-soldered by Marty; bring-up notes in each board's `LOG.md`.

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

Capture runs on pi5 from clones of the board repos. At 2026-12-28 the clones were at jerk 42b271d and Lorenz 9cfd406; `bench/` is identical at today's heads (jerk 08ffc9e, Lorenz 417bb64; last change to `bench/` 2026-12-16 in both). PENDING: tag `bench-freeze-2027-01-04` in both repos and update the pi5 clones to that tag.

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

- Location from 2026-12-28 on: next to the soldering bench and the Fios router. pi5 on Wi-Fi (Ethernet would also do; no change needed). Before that (bring-up, 2026-12-27/28): Marty's desk.
- Noise floor at this location, 2026-12-28 02:46 UTC, 11 min after power-up, integrators frozen, 10 s at 5 kS/s:

| Board | Frozen how | rms X / YM / Z (mV) | Mean X / YM / Z (mV) |
|---|---|---|---|
| Jerk 0006 | RST on (caps shorted, nodes at 0 V) | 1.08 / 1.09 / 1.13 | −48.9 / −48.0 / −49.5 |
| Jerk 0004 | RST on | 1.03 / 1.04 / 1.09 | −45.9 / −47.2 / −49.4 |
| Lorenz 1 | HOLD 7 (all three held) | 1.58 / 1.13 / 1.44 | (held values) |
| Lorenz 2 | HOLD 7 | 1.18 / 1.24 / 1.30 | (held values) |

  The jerk signals have a standard deviation of about 1 V, so the measurement noise is about 0.1 % of the signal. The Lorenz held values drift a few mV in 10 s (hold-switch leakage, expected).
- PENDING (sensor arrives Tue Dec 29): I2C temperature and humidity sensor on pi5; `capture.py` writes a reading into every record's `meta` (the `room_temp_C` field exists and is empty so far). Part of the frozen protocol for the official runs.

## 5. Jerk analysis rules

Why these rules exist: the jerk answer key comes from the circuit equation, so the data must be read in the same volts the equation uses, and anything the equation does not explain must be reported, not hidden.

1. **Answer key in raw ADC volts (changed 2026-12-28, replaces the offset correction).** The data are never corrected. The answer key is computed in the same raw ADC volts the methods see, the way the Lorenz calibration (`fit_cal.py`) already works: all three jerk equations, each with its own constant term, are fitted by least squares to each setting's **key record** (rep 0 of the session; reps 1-4 are scored; confirmed by Marty 2026-12-28), and the key is the fixed points and eigenvalues of the fitted equations (chaotic-jerk-circuit `bench/fit_eq.py key`). The channel offsets (about −47 mV at 0 V, seen in every calibration's RST segment) and any ADC scale error are absorbed into the key, so they cancel in scoring; eigenvalues are unaffected by either. First two boards, channel 0: x* = −1.068 / −1.067 V raw (jerk 0006, two sessions), −1.066 V (jerk 0004); eigenvalues within about 0.5 % of the design at every setting. The bottom of the swing (X below −2.1 V) is left out of the fit (rule 2, section 6).
2. **No masking, no filtering.** The bottom of X (X below about −2.15 V, about 9 % of the time) carries a ~3 kHz ripple of about 40 mV rms and an effect the equation does not explain (see 6). The data stay as recorded: no samples dropped, no filters added. Every method's delay span (how far back in time one embedding vector reaches) is reported, so a reader can see which methods could have touched that region. Near x* the ripple is absent (noise about 1 mV); a point near x* is typically 18 ms from the ripple region, and 5 % of them are under 4 ms away.
3. **What the jerk claim is.** The jerk boards follow their design equation in the region the benchmark uses (6). Far from the fixed point, at the bottom of X, there is an effect we have not explained, and it makes the attractor smaller than the equation predicts. Paper 1 states both.
4. **Bring-up data.** Records taken 2026-12-27/28 are bring-up data: they may be used to test the pipeline and to check the circuit (as in 6), never to tune a method. The scored records are taken after the freeze with this protocol.

## 6. Evidence: the jerk equation fitted from the board data (2026-12-28)

From the recordings themselves: smooth X, Y (= −YM), Z with a Savitzky-Golay filter, take dz/dt, and fit by least squares dz/dt = a·z + b·y + c·max(x − d, 0) + e·min(x − d, 0) + f, using samples with X above −2.1 V. In design units the ideal is a/b = A, c/b = 1, e/b = −1, f/b = −V0, d = 0. The two halves of |x| get separate coefficients so a bend in the wrong place would show.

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

## 7. Open before Jan 4

- [ ] Rebuild both firmware images from source and confirm the hashes (2).
- [ ] Tag `bench-freeze-2027-01-04` in both board repos; update the pi5 clones (3).
- [ ] Temperature and humidity sensor wired and logged in every record (4).
- [x] Answer key and equation fit committed as chaotic-jerk-circuit `bench/fit_eq.py` (86314c4, e316868).
- [ ] Confirm the warm-up time (3).
- [ ] DMM the Pico 3V3 / ADC_VREF on each jerk board, to tell circuit from ADC for the 1.8 % V0 (6). Not needed for scoring.
- [x] Key record = rep 0 of each setting, reps 1-4 scored (rule 1; Marty 2026-12-28).
- [ ] Marty signs off this file.

## Deviations after the freeze

(none yet)
