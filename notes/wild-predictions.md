# Wild-data predictions: DRAFT for Marty to sign before any wild data is opened

Drafted by Claude, 2026-12-26. **Not signed.** Nothing here has looked at the data: the raw files are not on x1prime (only `data/wild/README.md` and `SHA256SUMS`), and no plot, summary or statistic of them has been made. After Marty signs, this file is frozen (git tag `wild-predictions-signed`) and only then are the records opened.

The ladder (Marty, 2026-12-26): **laser works, ECG maybe, ENSO no way.** The point is to show what happens and name the gaps, not to score.

## Rules for all three (proposed, from scope-and-schedule.md)

- **Methods** (decision 9, Marty, 2026-12-29): delay embedding m = 3, lag 0.25 tau0, then **LQN** with the k rule, the primary method and the one these predictions are about. As a comparison, at their frozen settings on the same embedding: SINDy, RKNet, the reservoir read by LQN (pieces) and by SINDy (free run), and TISEAN `upo`. On one signal in development (`results/embed_models_check.txt`) no comparison method is clearly better than LQN (all within 10 %: 7-17 % without noise, 3-9 % at 1 %). The pretrained models (DynaMix, Panda) are not run on the wild data, since they were not tested on single-signal input in development, so L6, E4 and N3 are dropped unless Marty restores them before signing.
- **A candidate fixed point counts only if** it beats 19 of 20 IAAFT surrogates and the two halves of the record agree within their error bars. Otherwise it is reported as "not found", whatever the estimate.
- **Units:** eigenvalues per sample unless a physical sampling interval is given; predictions below are stated as unit-free ratios where possible.
- **How strict the checks are** (measured 2026-12-26 on 55 development systems, `results/wild_checks.txt`): of the true fixed points the single-signal pipeline finds, both checks together keep 26 % at 0 % noise, 25 % at 1 %, 9 % at 3 %, and pass almost no false ones (0.00-0.02 per record). The surrogate check alone keeps 50-59 %, with 0.05-0.13 false per record. So **a miss is the expected outcome even where a fixed point exists**, and is weak evidence of absence; a pass is strong evidence. The probabilities below are set with these rates. If Marty loosens the rule to the surrogate check alone, L2 rises to about 0.5 and N1/E2 fall accordingly.
- **What we know about our tools going in** (development systems, one signal): at best about half the fixed points are found; eigenvalues within 10 % in 19 % of cases without noise, 6 % at 1 % noise, about 0 % at 3 %. Rotation rates are measured far better than growth rates. So even where the physics predicts a clean answer, a miss is the likely outcome for growth rates, and is not evidence against the physics.

## 1. Santa Fe laser A ("works")

**Data:** the competition's own series, `laser-A.dat` + `laser-A.cont` (1,000 + 9,093 samples, intensity of a far-infrared 81.5 um 14NH3 laser, Hübner et al., PTB). The two files are used as one record of 10,093 samples, in order.

**Physics prior: Lorenz-Haken.** E, P, D obey the Lorenz equations with sigma = kappa / gamma_perp, b = gamma_par / gamma_perp, rho = pump / threshold + 1 (Haken 1975). Values:

- **sigma = 2, b = 0.25**: measured for the sister 15NH3 laser (Tin Win, Li, Malos & Heckenberg, Opt. Commun. 103, 479 (1993), as used by Dykstra, Li & Heckenberg, arXiv chao-dyn/9708012, Fig. 1). **Gap:** the fit for the 14NH3 laser of data set A is in Hübner, Weiss, Abraham & Tang, "Lorenz-like chaos in NH3-FIR lasers", in Weigend & Gershenfeld (eds.), *Time Series Prediction* (1994), not open access. If Marty or a library can get it, its values replace these before signing.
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
- **L2. Found.** That candidate passes the surrogate and split-half checks. *P = 0.3* (was 0.6 before the checks were measured: they keep only 9-26 % of real fixed points on development systems; the laser is cleaner and more periodic than most, hence above that range). **L3-L5 are conditional on L2.**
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

## Sign-off

- [ ] The 1994 Hübner et al. chapter checked, or the sister-laser values accepted as the prior.
- [ ] ECG lead and window, ENSO column confirmed.
- [ ] Probabilities edited as Marty sees fit.

Signed: ____________________ (Marty), date ________

**Decided (Marty, 2026-12-26):** both wild checks required (surrogates and split-half), so the probabilities below stand as written for that rule.
