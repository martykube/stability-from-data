# Expected results

The results we expect, committed before the scored run. Each is stated so the run can prove it wrong; P is the stated
probability, and ranges are the development 90 % ranges. P is a judgment from the development results; S1, S3 and S5
are calculated by resampling the development systems (`bench/p_values.py`, `results/p_values.txt`), and those are the
optimistic end, since the methods were tuned on those systems.

Writing them down first is what makes the run a test rather than a description. Each section leads in with what we
think we can predict and why, then states the claims. On the simulated systems we expect to do well, and predict how
well and in what order. On the boards, a real system with a known answer, we expect the same methods to hold up. On the
wild records we expect an estimate with bounds where the system is low-dimensional, and a quick, honest failure where it
is not.

## 1. Simulated systems

**Going in.** On the 55 three-dimensional development systems, LQN on the full state gets every eigenvalue within 10 %
for 51 % of fixed points at 0 % noise (90 % range 41-62 %) and 45 % at 1 % noise (34-57 %); SINDy does a little better
(59 % and 60 %). The pretrained models forecast well, but their forecasts carry almost no stability information: LQN on
a DynaMix forecast scores 5 %, on a Panda forecast 0 % (`notebooks/pretrained_models.ipynb`). From one signal every method
does worse. The held-out and new-parameter systems test whether those development numbers hold on systems no choice
was tuned on.

| | Prediction | P | Proved wrong if |
|---|---|---|---|
| S1 | LQN (full state) gets every eigenvalue within 10 % inside its development range: 41-62 % at 0 % noise, 34-57 % at 1 % | 0.7 | its held-out score falls outside either range |
| S2 | At 1 % noise the order is SINDy, then the reservoir (free run, read by SINDy) and LQN together, then RKNet, then the pretrained models | 0.5 | any method is out of that order beyond its resampling range |
| S3 | DynaMix and Panda score at most 20 % on every readout | 0.84 | any pretrained readout scores above 20 % |
| S4 | Every method scores lower from one signal (delay embedding) than from the full state | 0.9 | any method scores as well or better from one signal |
| S5 | Scores on the new-parameter systems are within the held-out systems' ranges: at most 5 of the 24 method and noise-level scores fall outside | 0.77 | 6 or more fall outside |

## 2. Circuit boards

**Going in.** The boards are real systems with a known answer: real noise, real drift, a real instrument. The jerk
board's answer is good to 1 %; the Lorenz board's growth rate only to about 10 % until its bound is settled
(`data/DATASETS.md` section 2). At the first bench location the jerk recordings carried a 2.9 kHz ripple that shrank the
attractor; on the clean rig the boards follow their design equations over the whole swing (`data/HARDWARE.md`
section 5). So we expect real data from a clean board to behave like simulated data at the same noise, and the two boards
of each design to agree.

| | Prediction | P | Proved wrong if |
|---|---|---|---|
| B1 | On clean records, the global fits (SINDy, RKNet, reservoir) do as well on jerk as on the simulated jerk-like systems at matched noise | 0.5 | any of them scores below its simulated range on jerk |
| B2 | The two boards of each design agree within their resampling ranges | 0.7 | any method's scores on two boards of one design differ beyond those ranges |
| B3 | LQN finds x* within 0.2 std on every jerk setting, from the full state | 0.6 | any jerk setting's x* is missed or off by more than 0.2 std |

## 3. Wild data

**Going in.** Here nobody knows the answer, so the claims are about what the pipeline will report. Where the physics
suggests a low-dimensional system (the laser), we expect an estimate with bounds; everywhere else we expect the checks to
fail quickly and say so, rather than report a fixed point that is not there. The records run from one expected to work
to ones expected to fail.

Only LQN carries predictions, after the frozen embedding rule; every other method runs and is reported as a comparison.
A candidate counts only if it beats 19 of 20 IAAFT surrogates and the two halves of the record agree on it
(`bench/wild_checks.py`). Those checks are strict: on the development systems they keep 23 % of the true fixed points
the one-signal pipeline finds at 0 % noise, 25 % at 1 % and 9 % at 3 %, and pass almost no false ones
(`results/wild_checks.txt`). From one signal, eigenvalues come within 10 % in 19 % of cases without noise, 6 % at 1 %
and about 0 % at 3 %, and rotation rates are measured far better than growth rates. So a miss is the expected outcome
even where a fixed point exists. The reasoning and sources behind each prior are in `notes/wild-predictions.md`.

### Santa Fe laser A: expected to work

10,093 samples of a far-infrared NH3 laser's intensity (both competition files, in order). **Prior:** the laser obeys
the Lorenz-Haken equations; with the sister laser's measured values (σ = 2, b = 0.25) and an unknown pump (ρ from 14.5
to 25), its fixed points are saddle-foci with |λr| / Im λc from 1.26 to 1.60 and a growth per turn of only 1.01 to
1.14. Intensity goes as x², so the two fixed points look like one.

| | Prediction | P |
|---|---|---|
| L1 | One saddle-focus candidate, not two | 0.8 |
| L2 | It passes both checks | 0.3 |
| L3 | If it passes: a saddle-focus, one real stable eigenvalue and a complex pair | 0.6 |
| L4 | If it passes: abs(λr) / Im λc in [1.0, 2.0] | 0.4 |
| L5 | If it passes: Re λc > 0, with a growth per turn in [1.0, 1.3] | 0.25 |

### ECG: maybe

MIT-BIH Normal Sinus Rhythm record 16265, lead 1, hour 2 (128 Hz). **Prior:** a noisy, stable limit cycle with no
accepted unstable fixed point; the quiet baseline between beats is a slow region, and slow regions look like fixed
points.

| | Prediction | P |
|---|---|---|
| E1 | Candidates appear near the baseline, the slowest part of each beat | 0.8 |
| E2 | None passes both checks | 0.7 |
| E3 | If one passes, it is stable or a slow node, not an unstable saddle-focus | 0.7 |

### ENSO: no

NOAA monthly Niño 3.4 anomaly (ERSSTv5), 1950 to the end of the file. **Prior:** delayed-oscillator theory gives a
fixed point with an oscillatory pair of period 2 to 7 years, but ENSO is driven by weather noise, locked to the seasons,
and the record holds only about 20 cycles.

| | Prediction | P |
|---|---|---|
| N1 | No candidate passes both checks | 0.85 |
| N2 | If one does, its rotation period is 2 to 7 years | 0.6 |

### Sunspots: at the edge

SILSO monthly mean total sunspot number, version 2.0, from 1749. **Prior:** an 11-year cycle with irregular amplitude,
long argued between low-dimensional chaos and a noisy oscillator; oscillator models have an unstable focus at zero
amplitude, where the count lingers at each minimum. About 24 cycles.

| | Prediction | P |
|---|---|---|
| SN1 | Candidates appear near solar minimum | 0.6 |
| SN2 | None passes both checks | 0.8 |
| SN3 | If one passes, it is an unstable focus with a rotation period of 9 to 13 years | 0.5 |

### Central Park daily maximum temperature: no

GHCN-Daily station USW00094728, TMAX, the whole record. **Prior:** the yearly cycle plus weather noise: a driven
oscillation, not an autonomous flow with a fixed point that one station could resolve.

| | Prediction | P |
|---|---|---|
| CP1 | Nothing passes both checks | 0.95 |
| CP2 | The "not our case" record check flags the record (periodic or steady) before any method runs | 0.4 |

### 10-year Treasury yield: no

FRED DGS10, the daily level, from 1962. **Prior:** close to a random walk with slow regime changes; no autonomous
low-dimensional dynamics to have a fixed point.

| | Prediction | P |
|---|---|---|
| T1 | Nothing passes both checks | 0.95 |
| T2 | The record check flags the record as trending | 0.3 |

### Bonn EEG, set A against set E: at the edge

Two of the five sets of Andrzejak et al. (2001): A, surface EEG from healthy volunteers with eyes open, and E,
intracranial EEG during epileptic seizures; each is 100 single-channel segments of 4097 samples (23.6 s at 173.61 Hz).
Each segment runs as its own record, and the claims count segments. **Prior:** the paper's surrogate tests found
nonlinear deterministic structure strongest during seizures and weakest in healthy eyes-open recordings, and seizure
activity is dominated by a strong rhythm; but each segment is short, and brain activity is high-dimensional and noisy.
So E is the better hope, and even there the checks should keep few candidates.

| | Prediction | P |
|---|---|---|
| BA1 | Fewer than 5 of the 100 set-A segments have a candidate that passes both checks | 0.85 |
| BE1 | More set-E segments than set-A segments have a candidate that passes both checks | 0.6 |
| BE2 | Fewer than 20 of the 100 set-E segments have a candidate that passes both checks | 0.8 |
| BE3 | Where a set-E candidate passes, it is unstable and rotates (a saddle-focus or an unstable focus) | 0.5 |
