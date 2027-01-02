# Circuit hardware

Two kinds of chaos you can hold in your hand: a jerk circuit and a Lorenz circuit, each on its own board, built so
that the true answer is known before any method looks at a recording. This page shows what they are, what the algebra
predicts, and what the boards measured; then the rules for their answer keys and the chain of custody for every
record. The reference tables (board IDs, rails, noise floors, software versions) are at the end, for anyone who
wants them.

## 1. The two circuits

| Jerk circuit | Lorenz circuit |
|---|---|
| ![Jerk board v1.1](https://raw.githubusercontent.com/martykube/chaotic-jerk-circuit/main/circuit/render/jerk-angle.png) | ![Lorenz board v1.0](https://raw.githubusercontent.com/martykube/chaotic-lorenz-circuit/main/circuit/render/lorenz-angle.png) |
| [chaotic-jerk-circuit](https://github.com/martykube/chaotic-jerk-circuit) | [chaotic-lorenz-circuit](https://github.com/martykube/chaotic-lorenz-circuit) |
| three op-amp integrators and a rectifier | three integrators and two analog multipliers |
| $`\dddot x = -A\ddot x - \dot x + \lvert x\rvert - V_0`$ | $`\dot x = \sigma(y - x),\ \dot y = x(\rho - z) - y,\ \dot z = xy - \beta z`$ |
| time unit about 4.74 ms; 8 settings of $`A`$ (0.571 to 0.833), $`V_0`$ = 1.004 V | time unit 35.25 ms; $`\sigma`$ = 10, $`\rho`$ = 28.04, $`\beta`$ = 2.679 |
| two saddle-foci, at $`x^* = \pm V_0`$ | a saddle at the origin and two saddle-foci $`C_\pm`$ |

Each board's Raspberry Pi Pico 2 records all three state variables. The derivations (how the parts set each
coefficient, the fixed points, the tolerances) are in each repository's `notebooks/MATH.md`, and checked in its
`notebooks/math.ipynb`.

![State diagrams from the two boards](hardware/state-diagrams.png)

*Four seconds from each board, from the first clean session at the farm location (2026-12-30). The orange points are
the fixed points fitted to that session; the trajectory comes near them on every turn but never stays. Script:
`data/hardware/make_figures.py`.*

## 2. What the algebra predicts, and what the boards measured

The answer key for each board is not the design: it is the board's own equations, fitted from its own recordings
(section 6), so parts tolerances and ADC offsets cancel. How close the fit comes to the design says how well each
board was built.

**Jerk**, the fixed point at $`x^* = -1`$, setting 0 ($`A`$ = 0.605), eigenvalues in units of the fitted time constant
(`bench/fit_eq.py key`, clean session 2026-12-30):

| | Fast decay $`\lambda_r`$ | Growth rate Re $`\lambda_c`$ | Rotation Im $`\lambda_c`$ |
|---|---|---|---|
| Design (MATH.md) | −0.837 | 0.116 | 1.086 |
| Parts as rated, 95 % range | −0.843 to −0.831 | 0.113 to 0.119 | 1.079 to 1.094 |
| Jerk 0006, measured | −0.840 | 0.116 | 1.085 |
| Jerk 0004, measured | −0.832 | **0.111** | 1.085 |

Board 0006 matches the design within about 1 % at every setting. Board 0004 does on the fast decay and rotation, but
its growth rate runs 3-4 % low at every setting (0.118 against 0.123 at setting 2, 0.108 against 0.112 at setting 6):
outside the parts band. On the 2026-12-28 session at the old location it was on the design (0.116); the cause is not
known. It does not affect scoring, since each board is scored against its own key.

**Lorenz**, eigenvalues per time unit (`bench/fit_cal.py`, opening calibration, clean session 2026-12-30):

| | $`C_+`$ growth rate | $`C_-`$ growth rate | Rotation ($`C_+`$ / $`C_-`$) | Fast decay ($`C_+`$ / $`C_-`$) |
|---|---|---|---|---|
| Design (MATH.md) | 0.093 | 0.093 | 10.22 | −13.87 |
| Parts as rated, uncalibrated, 95 % | ±0.049 | ±0.049 | ±1.5 % | ±1.1 % |
| Lorenz 1, measured | 0.092 | **0.078** | 10.07 / 10.10 | −13.68 / −13.66 |
| Lorenz 2, measured | 0.097 | **0.079** | 10.04 / 10.06 | −13.69 / −13.66 |

Both boards are inside the parts band. Both show the same gap: $`C_-`$ grows more slowly than $`C_+`$, though the
ideal equations are symmetric. A 5 mV offset on one multiplier input gives a gap of the same size and sign in the
circuit model; not yet confirmed on the boards. The closing calibration agrees with the opening one within 2 % on the
growth rates and 0.2 % on the rest.

**How tight the keys are.** Jerk: the key from rep 0 and the mean of reps 1-4 agree within 0.11 % in every eigenvalue
(both boards, all 8 settings, bring-up records); the bound is 1 %. Lorenz: repeated calibrations agree within 0.3 %; a
simulated calibration puts the growth rate within 0.009 (about 10 %) and the other eigenvalues within 0.4 %. The
Lorenz bound, stated conservatively: growth rate within 0.016 (about 20 %), other eigenvalues within 1 %
(`data/DATASETS.md` section 2); the offset check may tighten it (section 7).

## 3. Boards and firmware

| Board | Design rev (tag) | Firmware | Firmware source | .uf2 SHA-256 |
|---|---|---|---|---|
| Jerk 0006, 0004 | v1.1 (`board-v1.1`, e9c7cbf) | 0.3 | chaotic-jerk-circuit 08ffc9e | `95e22d69…64dcd4bc3` |
| Lorenz 1, 2 | v1.0 (`board-v1.0`, 5fb50b6) | 0.2 | chaotic-lorenz-circuit d28d7aa | `2f8afbf1…f826ba8` |

The tags match what JLCPCB built: no file under `jlcpcb/` changed after either order. Full hashes, board IDs and
rails are in the reference section. Firmware built with Pico SDK 2.2.0 on beelink; jerk 0.3 writes all six switch
lines on one clock edge and carries the Lorenz switch-timestamp fix. Both jerk boards were reflashed to 0.3 on
2026-12-28 02:14 UTC; earlier jerk records are firmware 0.2 (the `fw` field in each record says which).

## 4. How a session runs

Capture runs on pi5, a Raspberry Pi 5, from clones of the board repositories. Per board, one **session** =
`capture.py session --board N --port <by-id path>`, run as a `systemd-run --user` unit:

| | Jerk | Lorenz |
|---|---|---|
| Calibration | 10 integrator ramps: AOFF + CAL, RST held, released 20 ms into a 150 ms record at 50 kS/s | hold-and-release, firmware sequence `CAL 3 360 60 5 80` (120 releases per signal; run 60 ms, freeze 5 ms, release 80 ms), 5 kS/s |
| Runs | 5 x 62 s at each of the 8 settings (sel 0-7), 5 kS/s, RST released 50 ms in | 5 x 62 s, 5 kS/s |
| Closing calibration | none (long CAL holds are not allowed on jerk boards: YM reaches about 3.8 V, above U7's 3.3 V supply) | the same calibration again |
| Discard | first 2 s of every run (settling) | first 2 s |
| Length | about 42 min | about 15 min |

Warm-up: at least 10 minutes powered before a session (confirmed 2027-01-02 from the bring-up records). After the
farm's move on 2026-12-30, the jerk boards' integrator offsets (RST held) moved by at most 1.9 mV between 1 and 33 min
after power-up, under 0.1 % of the signal range; the first Lorenz session, started 11 min after power-up, gave opening
and closing calibrations that agree within 2 % on the growth rates and 0.2 % on the rest. A cold start was not
logged minute by minute, so 10 minutes is a margin, not a measured settling time.

**Where the data go.** `data/bench/board<N>/` in each repository's pi5 clone, one `.npz` per record with a JSON
`meta` field (board, Pico ID, firmware, rates, switch events, notes). Nightly at 02:30, beelink pulls everything into
`/data/marty/bench-data/{jerk,lorenz}/board<N>/` and checks every file's SHA-256 against pi5; the nightly backup
copies it off site. The scored recordings are deposited on Zenodo at the scored-run release (`data/DATASETS.md`
section 5).

## 5. Rig

**The farm location (from 2026-12-30, for every scored session):** on the floor next to the soldering bench, on its
own power strip (pi5's supply and the USB hub's supply only), the pi5 and both supplies as far from the boards as the
cables allow, each board on a short (6 in) USB cable to the hub, pi5 on Wi-Fi.

**Why it matters.** At the earlier spot on the soldering bench, next to the router, the jerk X channel picked up a
2.9 kHz ripple at the bottom of its swing and the attractor came out smaller. Moving the rig removed both; the hunt
is written up in chaotic-jerk-circuit `doc/results/ripple-and-equation-fit.md`. On the clean rig the jerk boards follow
their design equation over the whole swing, with 0.01 % of the variance unexplained.

**Check after any move or rig change:** a 10 s sel 4 record at 50 kS/s on each jerk board, ripple below 5 mV rms
while X < −2.15 V (`ripple.py`, kept with the diagnostics in beelink `/data/marty/bench-diagnostics/2026-12-29-ripple/`),
plus a noise floor (`noise_floor.py` on pi5). The noise floor at the farm location is about 0.03-0.3 % of the signal
(reference section).

**Room temperature and humidity (a planned rig change, declared before the freeze).** `capture.py` in both board
repositories reads a Sensirion SHT45 on pi5's I2C bus (`bench/roomsensor.py`) at the end of every record and writes
`room_temp_C`, `room_rh_pct` and `room_sensor` into its `meta`. A missing sensor writes nulls and says why; it never
stops a capture or voids a record. The sensor arrives after the freeze (expected Jan 5) and is logged from the first
session after it is installed, which follows the ripple check and a noise floor; the paper says which sessions
carry nulls. Installing it: enable I2C on pi5 (`dtparam=i2c_arm=on`, one reboot), wire it near the boards and away
from pi5's heat, and check `python3 bench/roomsensor.py` gives a sane reading.

## 6. Answer-key rules

These decide how each board's true answer is made and which records count. They are frozen with `v1.0.0`.

1. **The key is fitted in raw ADC volts, from the session's own data.** The data are never corrected; the answer key
   is computed in the same volts the methods see, so channel offsets (about −47 mV on the jerk boards) and any ADC
   scale error are absorbed and cancel in scoring.
   - **Jerk:** all three equations, each with its own constant term, are fitted by least squares to each setting's
     **key record**, rep 0; reps 1-4 are scored. The key is the fitted equations' fixed points and eigenvalues
     (chaotic-jerk-circuit `bench/fit_eq.py key`, every sample of the swing). There is no closing calibration, so
     drift within a session is measured instead: the key is also fitted on every scored rep (a check, never used for
     scoring) and the spread across reps 0-4 is reported per setting.
   - **Lorenz:** the three equations are fitted to the opening calibration's hold-and-release runs (chaotic-lorenz-circuit
     `bench/fit_cal.py`); the key is their fixed points and eigenvalues. The closing calibration is fitted the same
     way and the difference is reported as drift. The $`C_+`$/$`C_-`$ growth-rate gap is reported as measured.
2. **No masking, no filtering; the rig state goes with every record.** No samples are dropped and no filters added.
   Scored records are taken at the farm location after the ripple check passes (section 5); each session's `LOG.md`
   and record `meta` say where and on which rig it ran. A disturbance found anyway is kept and scored as recorded,
   reported as a deviation with its size (rms, where in the swing), and a clean repeat session is taken if time
   allows, with both reported. Every method's delay span (how far back one embedding vector reaches) is reported.
3. **Bring-up data are for testing, never tuning.** Records before the freeze (2026-12-27 to 2026-12-30) may test the
   pipeline and check the circuit, never tune a method. The scored records are taken after the freeze with this
   protocol.

## 7. Open before the freeze (hardware)

- [x] Rebuild both firmware images from source and confirm the hashes (section 3): both byte-identical to `firmware/FROZEN`
      (jerk 95e22d69, Lorenz 2f8afbf1; Pico SDK 2.2.0, arm-none-eabi-gcc 13.2.1, 2027-01-02).
- [ ] Tag `v1.0.0` in both board repositories; update the pi5 clones to that tag (section 4).
- [x] Lorenz bound stated conservatively (2027-01-02, section 2). Optional before `v1.0.0`: check the fitted offsets
      against the multiplier-offset explanation for the $`C_\pm`$ gap, which may tighten it.
- [x] Confirm the warm-up time from the bring-up drift (section 4): 10 minutes stands (2027-01-02).
- [ ] SHT45 installed on pi5 (expected Jan 5, after the freeze; declared in section 5).
- [ ] Not needed for scoring: DMM the Pico 3V3 on each jerk board, to tell circuit from ADC for the jerk $`V_0`$ reading
      1.8 % high (chaotic-jerk-circuit `doc/results/ripple-and-equation-fit.md`); look into jerk 0004's low growth rate
      (section 2).

## Reference: board and rig details

**Boards.** Hand-soldered; Picos in socket strips; J1 debug header fitted. Bring-up notes in each board's `LOG.md`
(`bench-data/<circuit>/board<N>/LOG.md`, kept and synced with the records, not in git).

| Board | Design rev | ID on board | Pico 2 H unique ID | Assembled |
|---|---|---|---|---|
| Jerk 0006 | v1.1 | JLC serial 0006 (break-off rail; written on the board) | 6E09C25917FF1EBB | 2026-12-27 |
| Jerk 0004 | v1.1 | JLC serial 0004 | 4042B6AD1089F13F | 2026-12-27 |
| Lorenz 1 | v1.0 | hand label "1" (no JLC serial) | 84ABE3331AAC251C | 2026-12-27 |
| Lorenz 2 | v1.0 | hand label "2" | 624207E29EA7BC65 | 2026-12-28 |

Each record names its board by the Pico ID; pi5 opens each board by its serial-number path
(`/dev/serial/by-id/...<Pico ID>...`), so the port order does not matter.

**Firmware hashes (.uf2, SHA-256).**

- Jerk 0.3 (chaotic-jerk-circuit 08ffc9e): `95e22d6982decedc4edec4fc72dd2eeca04978770c477d1ae625a1364dcd4bc3`
- Lorenz 0.2 (chaotic-lorenz-circuit d28d7aa): `2f8afbf19bab99cfdbe3466af1ffbe874ce01096a7710f94bfedcbd64a826ba8`

**Rails**, measured at J1 with a DMM (pin 10 = GND). The jerk "−5V" net is −3.9 V by design (DESIGN.md, v1.1 sheet
notes).

| Board | VREF | + rail | − rail |
|---|---|---|---|
| Jerk 0006 | 2.50 | +5VA 5.02 | −3.91 |
| Jerk 0004 | 2.5 | 5.0 | −3.8 |
| Lorenz 1 | 2.5 | +12 (U5 raw +16) | −12 (U5 raw −16) |
| Lorenz 2 | 2.5 | +12 (+16) | −12 (−16) |

**Capture host.** pi5: Raspberry Pi 5 8 GB, NVMe, Debian 12, kernel 6.12.119+rpt-rpi-2712, Python 3.11.2, numpy
1.24.2, pyserial 3.5; boards on a powered Genesys USB 3.2 hub. At 2026-12-28 the clones were at jerk 42b271d and
Lorenz 9cfd406; `bench/` is identical at jerk 08ffc9e and Lorenz 417bb64 (last change to `bench/` 2026-12-16 in both).

**Noise floor at the farm location**, 2026-12-30 03:50 UTC, about 35 min after power-up, integrators frozen, 10 s at
5 kS/s (`noise_floor.py`):

| Board | Frozen how | rms X / YM / Z (mV) | Mean X / YM / Z (mV) |
|---|---|---|---|
| Jerk 0006 | RST on | 0.31 / 0.34 / 0.47 | −48.0 / −46.8 / −49.1 |
| Jerk 0004 | RST on | 2.56 / 2.56 / 2.62 | −49.7 / −51.8 / −53.1 |
| Lorenz 1 | HOLD 7 | 2.28 / 2.86 / 1.82 | (held values) |
| Lorenz 2 | HOLD 7 | 0.61 / 0.80 / 1.02 | (held values) |

Jerk 0004 is the exception: its noise is common to all three channels (correlation 0.99), mostly a 4.9 Hz tone with
15 Hz harmonics, so it comes from the ADC reference or ground (Pico 3V3, USB cable or hub port), not the circuit. It
was there at the old location too, smaller (1.0 mV). Still 0.26 % of the jerk signal's standard deviation; under rule
2 the board stays usable and the tone is reported. Next: swap 0004's cable and hub port. The Lorenz rms includes the
hold drift (a few mV in 10 s, from hold-switch leakage).

**Noise floor at the old location** (soldering bench, next to the router), kept for the record, 2026-12-28 02:46 UTC,
11 min after power-up, integrators frozen, 10 s at 5 kS/s:

| Board | Frozen how | rms X / YM / Z (mV) | Mean X / YM / Z (mV) |
|---|---|---|---|
| Jerk 0006 | RST on (caps shorted, nodes at 0 V) | 1.08 / 1.09 / 1.13 | −48.9 / −48.0 / −49.5 |
| Jerk 0004 | RST on | 1.03 / 1.04 / 1.09 | −45.9 / −47.2 / −49.4 |
| Lorenz 1 | HOLD 7 (all three held) | 1.58 / 1.13 / 1.44 | (held values) |
| Lorenz 2 | HOLD 7 | 1.18 / 1.24 / 1.30 | (held values) |

The jerk signals have a standard deviation of about 1 V, so the measurement noise is about 0.1 % of the signal.
