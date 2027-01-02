# Wild-data predictions: the reasoning behind them

The predictions themselves, with their probabilities, are in `results/EXPECTED_RESULTS.md` section 3; this note keeps the priors, sources and record choices behind them.

Nothing here has looked at the data. The records were downloaded and hashed on 2026-12-21 (laser, ECG, ENSO), 2026-12-30 (sunspots, Central Park, Treasury) and 2027-01-01 (Bonn EEG); only file sizes, types and line counts have been checked. The redistributable ones are committed in `data/wild/raw/`; the laser and the Bonn EEG are not (`data/wild/README.md`). The records are opened only after the `v1.0.0` tag.

The ladder (Marty, 2026-12-26): **laser works, ECG maybe, ENSO no way.** The point is to show what happens and name the gaps, not to score.

## Rules for all records (proposed, from history/scope-and-schedule.md)

- **Methods** (decision 9, Marty, 2026-12-29; widened 2026-12-30): the frozen embedding rule, then **LQN** with the k rule, the primary method and the only one these predictions are about. Every other frozen method also runs on the wild data at its frozen settings and is reported as a comparison, with no predictions (`bench/METHODS.md`, section 5). On one signal in development no comparison method is clearly better than LQN (`results/embed_models_check.txt`: all within 10 % on 3-17 % of systems), and DynaMix short forecasts score 1 % (`results/embed_dynamix_check.txt`), so L6, E4 and N3 stay dropped unless Marty restores them before signing.
- **A candidate fixed point counts only if** it beats 19 of 20 IAAFT surrogates and the two halves of the record agree within their error bars. Otherwise it is reported as "not found", whatever the estimate.
- **Units:** eigenvalues per sample unless a physical sampling interval is given; predictions below are stated as unit-free ratios where possible.
- **How strict the checks are** (measured on 55 development systems, `results/wild_checks.txt`; first run 2026-12-26 on AWS, rerun 2026-12-31 on the beelink with the shared LQN code, numbers below from the rerun): of the true fixed points the single-signal pipeline finds, both checks together keep 23 % at 0 % noise, 25 % at 1 %, 9 % at 3 %, and pass almost no false ones (0.00 per record; at most 0.02 in the first run). The surrogate check alone keeps 47-58 %, with 0.07-0.09 false per record. So **a miss is the expected outcome even where a fixed point exists**, and is weak evidence of absence; a pass is strong evidence. The probabilities below are set with these rates. If Marty loosens the rule to the surrogate check alone, L2 rises to about 0.5 and N1/E2 fall accordingly.
- **What we know about our tools going in** (development systems, one signal): at best about half the fixed points are found; eigenvalues within 10 % in 19 % of cases without noise, 6 % at 1 % noise, about 0 % at 3 %. Rotation rates are measured far better than growth rates. So even where the physics predicts a clean answer, a miss is the likely outcome for growth rates, and is not evidence against the physics.

## 1. Santa Fe laser A ("works")

**Data:** the competition's own series, `laser-A.dat` + `laser-A.cont` (1,000 + 9,093 samples, intensity of a far-infrared 81.5 um 14NH3 laser, Hübner et al., PTB). The two files are used as one record of 10,093 samples, in order.

**Physics prior: Lorenz-Haken.** E, P, D obey the Lorenz equations with sigma = kappa / gamma_perp, b = gamma_par / gamma_perp, rho = pump / threshold + 1 (Haken 1975). Values:

- **sigma = 2, b = 0.25**: measured for the sister 15NH3 laser (Tin Win, Li, Malos & Heckenberg, Opt. Commun. 103, 479 (1993), as used by Dykstra, Li & Heckenberg, arXiv chao-dyn/9708012, Fig. 1). **Decided 2027-01-02: these values stand.** The fit for the 14NH3 laser of data set A is in Hübner, Weiss, Abraham & Tang, "Lorenz-like chaos in NH3-FIR lasers", in Weigend & Gershenfeld (eds.), *Time Series Prediction* (1994), not open access and not found, so the sister laser's values are the prior.
- **rho**: chaos needs rho > rho_H = sigma (sigma + b + 3) / (sigma - b - 1) = 14.0 for these values; the operating point is not known, so predictions span rho = 14.5-25.
- Dimension 2.0-2.3 was measured for this laser's chaos (Hübner, Abraham & Weiss, Phys. Rev. A 40, 6354 (1989)), consistent with Lorenz-Haken.

**What Lorenz-Haken predicts at C± (sigma = 2, b = 0.25, rho = 14.5-25), all unit-free:**

| | rho 14.5 | rho 18 | rho 25 |
|---|---|---|---|
| Re lambda_c / Im lambda_c | 0.002 | 0.010 | 0.021 |
| growth per turn, exp(2 pi Re/Im) | 1.01 | 1.07 | 1.14 |
| abs(lambda_r) / Im lambda_c | 1.60 | 1.45 | 1.26 |

**Predictions (P = Claude's stated probability, for Marty to edit):**

- **L1. One fixed point, not two.** Intensity is proportional to x², so C+ and C- give the same intensity: a delay embedding of intensity should show one saddle-focus candidate. *P = 0.8.*
- **L2. Found.** That candidate passes the surrogate and split-half checks. *P = 0.3* (was 0.6 before the checks were measured: they keep only 9-25 % of real fixed points on development systems; the laser is cleaner and more periodic than most, hence above that range). **L3-L5 are conditional on L2.**
- **L3. Type.** It is a saddle-focus: one real stable eigenvalue and a complex pair. *P = 0.6.*
- **L4. Rotation vs decay.** abs(lambda_r) / Im lambda_c falls in [1.0, 2.0] (the prior gives 1.26-1.60). *P = 0.4.*
- **L5. Growth.** Re lambda_c > 0 with growth per turn in [1.0, 1.3]. *P = 0.25*: the instability is tiny, and our tools measure growth worst.
- ~~**L6. DynaMix** finds a slow point near the same place, gets the rotation within 20 %, and calls the spiral damped (as on Lorenz, Dec 26). *P = 0.5.*~~ Dropped with decision 9.

## 2. ECG ("maybe")

**Data:** MIT-BIH Normal Sinus Rhythm record 16265 (the database's first record), **lead 1, hour 2** (samples 460,800-921,599 at 128 Hz; the first hour is skipped as settling), chosen by rule, not by looking.

**Physics prior:** normal sinus rhythm is a noisy, stable limit cycle with heart-rate variability; there is no accepted unstable fixed point in the cardiac dynamics. In a delay embedding the isoelectric baseline (the quiet stretch between beats) is a slow region, so tools will see slow points there.

**Predictions:**

- **E1. Candidates appear near the baseline** (the slowest part of each beat). *P = 0.8.*
- **E2. None passes both checks**: either the halves disagree (heart rate drifts) or surrogates match it. *P = 0.7.*
- **E3. If one does pass, it is stable or a slow node, not an unstable saddle-focus.** *P = 0.7.*
- ~~**E4. DynaMix** produces slow points near the baseline that fail the checks. *P = 0.6.*~~ Dropped with decision 9.

What the ECG teaches if E2 holds: a slow region is not a fixed point; real systems need a test that tells them apart.

## 3. ENSO ("no way")

**Data:** NOAA CPC monthly Niño 3.4 index, ERSSTv5, **the anomaly column** (1991-2020 base), 1950 to the end of the file, as given.

**Physics prior:** delayed-oscillator theory (Suarez & Schopf 1988; Battisti & Hirst 1989) gives a fixed point with an oscillatory pair of period roughly 2-7 years, but ENSO is strongly driven by weather noise and locked to the seasonal cycle, and the record holds only about 20 cycles in roughly 900 samples.

**Predictions:**

- **N1. No candidate passes both checks.** *P = 0.85.*
- **N2. If one does, its rotation period is 2-7 years.** *P = 0.6 (conditional).*
- ~~**N3. DynaMix** forecasts plausibly but its slow points fail the checks. *P = 0.6.*~~ Dropped with decision 9.

What ENSO teaches: the gaps, in order: too few cycles, noise-driven, seasonally forced, and an observation (one index) of a high-dimensional system.

## 4. Sunspots ("edge")

Added 2026-12-30 (Claude's draft, data not opened: downloaded and hashed only, `data/wild/README.md`).

**Data:** SILSO monthly mean total sunspot number, version 2.0, `sunspots-silso-SN_m_tot_V2.0.csv`, **column 4** (the
monthly mean), the whole file from 1749, in order. Months marked missing (−1) are dropped and counted; no smoothing,
no square-root transform.

**Physics prior:** the solar dynamo gives a cycle of about 11 years (22 for the magnetic field) with irregular
amplitude. Whether that irregularity is low-dimensional chaos or a noisy, nonlinear oscillator has been argued for
decades (claims of low-dimensional chaos from the 1980s-90s; stochastic oscillator models since), and the record holds
only about 24 cycles in about 3,300 samples. Oscillator models (van der Pol-like) have an unstable focus at zero
amplitude, and the sunspot number lingers near zero at each minimum.

**Predictions:**

- **SN1. Candidates appear near solar minimum** (low counts, the slowest part of each cycle). *P = 0.6.*
- **SN2. None passes both checks:** with about 24 cycles and noise-driven amplitudes, either the halves disagree or the
  surrogates match it. *P = 0.8.*
- **SN3. If one does pass, it is an unstable focus whose rotation period is 9-13 years.** *P = 0.5 (conditional).*

What sunspots teach if SN2 holds: a record this short cannot settle the old chaos-or-noise question by this route either.

## 5. New York Central Park daily temperature ("no way")

Added 2026-12-30 (draft; data not opened).

**Data:** GHCN-Daily station USW00094728, `ghcnd-USW00094728.csv.gz`, **element TMAX** (daily maximum temperature,
tenths of °C), the whole record, in date order. Days without a TMAX value are dropped and counted; observation flags
are kept as given (a value with a quality flag set is dropped and counted).

**Physics prior:** daily temperature at one place is the yearly cycle plus weather noise. Weather has no
low-dimensional fixed point that a single station's maximum temperature could resolve, and the yearly forcing makes the
record a driven oscillation, not an autonomous flow.

**Predictions:**

- **CP1. Nothing passes both checks.** *P = 0.95.*
- **CP2. The "not our case" record check flags the record (periodic or steady)** before any method runs. *P = 0.4*: the
  yearly line dominates, but daily weather adds a large broadband part, so the check may let it through.

What the weather record teaches: whether the checks hold on a long, noisy, strongly forced record with plenty of data.

## 6. 10-year U.S. Treasury yield ("no way")

Added 2026-12-30 (draft; data not opened).

**Data:** FRED series DGS10 (Federal Reserve H.15, 10-year constant-maturity yield, percent), `fred-DGS10.csv`, **the
level**, the whole file from 1962, in date order. Days with no value (holidays, marked ".") are dropped and counted.

**Physics prior:** a market rate is close to a random walk with slow regime changes (policy eras, inflation); there is
no autonomous low-dimensional dynamics to have a fixed point.

**Predictions:**

- **T1. Nothing passes both checks.** *P = 0.95.*
- **T2. The record check flags the record as trending** (a straight line explains most of its variance). *P = 0.3*:
  the long rise to 1981 and fall afterwards is a hump, not a line.

What the Treasury record teaches: whether slow regime changes in a random walk can pass for a fixed point.

## 7. Bonn epilepsy EEG ("edge")

Added 2027-01-01 (downloaded and hashed only, `data/wild/README.md`; no values looked at).

**Data:** Andrzejak et al., Phys. Rev. E 64, 061907 (2001), **set A** (`Z.zip`, surface EEG, healthy volunteers, eyes
open) and **set E** (`S.zip`, intracranial EEG during seizures), chosen before download as the paper's control against
seizure pair. 100 segments per set, 4097 samples each at 173.61 Hz (23.6 s), artefacts already removed by the authors.
**Each segment is its own record**, in the file's order, no filtering; the claims count segments.

**Physics prior:** the paper's own result is that surrogate tests reject linear stochastic models most strongly during
seizures and least for healthy eyes-open recordings; seizure EEG carries a dominant rhythm, and low-dimensional models
of seizure onset have a fixed point that loses stability through an oscillation. Against that: each segment is short,
scalp EEG is a sum over a very high-dimensional system, and the checks keep only about a quarter of real fixed points on
the development systems. Length against the time-scale rule (`bench/METHODS.md` section 6) can only be judged once the
turn is measured; a dominant rhythm of a few Hz would give well over 100 turns per segment.

**Predictions:** BA1, BE1-BE3 in `results/EXPECTED_RESULTS.md` section 3.

What the Bonn sets teach: whether a strong rhythm in a real, high-dimensional system is enough for the checks to let a
fixed point through, and whether they keep refusing where there is none.
