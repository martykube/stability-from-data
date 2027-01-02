# Proposal: Unstable fixed points and their stability from data

*Working title:* **"How well can we recover unstable fixed points and their eigenvalues from time series? A ground-truth benchmark of local and learned-model methods"**

Target journal: *Chaos, Solitons & Fractals*. Alternates: *Chaos* (AIP), *Physical Review E*, *Physica D*, *Nonlinear Dynamics*.

Status: plan, 2026-12-14. Fresh-eyes paper: modern methods only, no retrospective. Literature: web search plus a first Google Scholar pass (see `lit-scholar-2026-12-14.md`).

---

## Thesis (Marty, 2026-12-15)

> Given an aperiodic time series, a dynamical-systems analysis can find the underlying system's fixed points and characterize their stability locally, and can say when the data do not support an answer.

(The last clause is our addition: it is what the trust grades and the wild data test.)

## 0. The arc: crawl, walk, run

Marty's framing (2026-12-14). Each stage earns trust in the method before the next, harder one, and each step loses some ground truth:

| Stage | Data | Truth | What it proves |
|---|---|---|---|
| **Crawl** | Simulated systems (dysts, Rössler, jerk, Lorenz-96, ENSO toy models) | Exact | The methods work and where they break: noise, sampling, data length, saddle index |
| **Walk** | The Chaotic Jerk Circuit: real noise, drift and ADC, 5 boards | Known from part values, ±0.7 % after self-calibration | The methods survive real measurements, and their error bars are honest |
| **Run** | Gnarly real data: weather/climate (ENSO, Niño 3.4 + warm water volume) and physiology (EKG, e.g. PhysioNet) | None, or a published reduced model | What the methods say when nobody knows the answer |

The rule: we don't trust a "run" result unless the same method, with the same settings, passed crawl and walk. That ordering is the paper's argument, not just the work plan.

Scope: crawl + walk are the core of the first paper (§4–§7). Run starts in that paper as a demonstration (ENSO), and is the natural follow-on: weather and EKG application papers built on the benchmark.

---

## 1. Pitch

Given a time series, and sometimes a model: where are the system's unstable fixed points, and what are their eigenvalues? Dynamics live and die near these points. They organize chaos (a Shilnikov saddle focus), set when oscillations start, and decide whether a learned model behaves like the real system when pushed off its training data. **The core test:** take systems with known equations, estimate the fixed points and eigenvalues from data alone, and score the estimates against the analytic answer. Then do the same on a circuit we build, whose model comes from its component values, and on climate data with a published reduced model.

## 2. Why now (relevance)

The question is active in several communities that rarely cite each other:
- **Climate tipping and resilience:** estimating the leading eigenvalue from data (Boers 2021; Morr et al. 2024; Weinans et al. 2021 compare multivariate resilience indicators).
- **Ecology:** S-map Jacobians from short, noisy series (Deyle et al. 2016; Kawatsu 2024 on S-map bias).
- **ML dynamical-systems reconstruction:** fixed points of trained RNNs and PLRNNs (Sussillo & Barak 2013; Durstewitz 2017; Eisenmann et al. 2023 find all fixed points and cycles of a PLRNN), reservoir models of Lorenz (Kobayashi et al. 2021), and evidence that low forecast error doesn't imply right Jacobians (2024; Jacobian matching 2025–26).
- **AI weather:** the question there is whether learned models' local linear response is physical. Pangu passes idealized dynamical tests (Hakim & Masanam 2024), while GraphCast's tangent linear and adjoint are unphysical (Tian et al. 2026, GRL).

## 3. Gap (after the first Scholar pass)

- **Most stability-from-data work is about stable equilibria jostled by noise** (tipping, resilience, LIM/ENSO). Estimating **unstable** fixed points that a chaotic or oscillating trajectory only passes near is a different, harder regime. It gets less attention, and the methods are scattered.
- **Benchmarks exist for neighboring targets, not this one.** Kaptanoglu et al. 2023 benchmark SINDy on the dysts chaos database (scored on coefficients and forecasts), Weinans et al. 2021 compare resilience indicators (stable equilibria), and the DSR community scores attractor geometry. We found no cross-family benchmark scored on fixed-point location, eigenvalues and stability type against exact truth.
- **Calibration is almost never checked:** do the reported intervals contain the true eigenvalue at their stated rate?
- **"Good forecasts, wrong local dynamics"** has been shown for statistics and Lyapunov spectra. We found no systematic study for fixed-point eigenvalues.

Claims are "not found in a first pass". Before writing the intro, run a deeper check: forward citations of Kaptanoglu 2023, Kobayashi 2021, Weinans 2021, Barter 2021 and Eisenmann 2023.

## 4. Research questions

- **RQ1. Local estimators.** Locally weighted linear and affine regression in a delay or state embedding (S-map style), local DMD with total least squares, an affine fixed-point iteration (fit z' = Az + c, take z* = (I − A)⁻¹c, recentre, iterate), and the diagonal constraint for delay coordinates. Where do they work? Variables: noise, sampling rate relative to the rotation rate, data length, how closely the trajectory approaches the point, saddle index ν = Re λ_c/|λ_r|, and time-scale separation.
- **RQ2. Global learned models, then linearize.** E-SINDy and weak SINDy, a neural ODE, a reservoir computer and a PLRNN. Fit, then Newton for fixed points and autodiff for Jacobians. **Hypothesis:** forecast skill and fixed-point/eigenvalue accuracy are only weakly correlated.
- **RQ3. Uncertainty.** Bootstrap (local methods), ensembles (SINDy, neural ODE), and coverage of nominal 90 % intervals. Which eigenvalue is systematically biased, and why? Candidates: curvature and errors-in-variables pulling the stable real eigenvalue.
- **RQ4. Real data.** (a) A circuit with an analytic model. (b) ENSO, against the recharge-oscillator model.

## 5. Data

**Simulated, exact truth.**
- `dysts` (130+ published chaotic ODEs): compute every fixed point and Jacobian numerically to machine precision, then select systems with saddle foci, saddles and spirals.
- Hand-picked: Rössler, a jerk/ACT system with tunable ν (to cross the Shilnikov threshold ν = 1), Lorenz-63, and a Shilnikov homoclinic system.
- Weather/climate toys: Lorenz-96 (the standard AI-weather testbed), the ENSO recharge oscillator (Jin 1997), and a low-order blocking model (Charney–DeVore type, with known unstable steady states).
- Protocol: observe the full state or a single variable (delay embedding); measurement noise 0–5 %; sampling 5–100 samples per rotation; lengths 10²–10⁵ rotations; multiple seeds.

**Experimental.**
- **A circuit we build** (jerk or Chua type, saddle focus, about $30 in parts). Model from measured component values, logged with a USB oscilloscope or ADC. Repeat at several component settings to move ν across 1.
- Public circuit data on Zenodo (Minati et al., single-transistor oscillators with SPICE models): 10.5281/zenodo.14586009, 10.5281/zenodo.22857591.
- **Climate:** Niño 3.4 SST plus warm water volume (NOAA, monthly since 1980), compared with recharge-oscillator and LIM eigenvalues in the literature.
- Optional: ask István Kiss (Saint Louis University) for electrochemical oscillator data.

## 6. Metrics

Fixed-point location error; eigenvalue error (relative; λ_r, Re λ_c and Im λ_c separately); stability-type accuracy; interval coverage; failure rate (no convergence or wrong basin); forecast skill (for RQ2); wall-clock cost.

## 7. Paper outline (~20–25 pp)

1. Introduction: fixed points organize dynamics; why estimating them from data matters now (tipping, learned models, AI weather).
2. Background: fixed points of flows and delay maps; local and global estimation families.
3. Methods: local estimators (incl. affine iteration and the diagonal constraint); global models + linearization; uncertainty.
4. Benchmark: systems, ground truth, observation protocol, metrics. Open-source release.
5. Results I: local estimators. Accuracy maps; the biased eigenvalue and a correction.
6. Results II: learned models. Forecast skill versus fixed-point accuracy.
7. Results III: the circuit and ENSO.
8. Discussion: practical guidance; what this implies for validating AI weather and climate emulators.

## 8. Plan (part-time; the mini PC is enough)

| Phase | Work | Time |
|---|---|---|
| 0 | Deeper novelty check; read the closest 8–10 papers; fix scope | 1 week |
| 1 | Benchmark harness: dysts + fixed-point truth, observation protocol | 1–2 weeks |
| 2 | Local estimators + accuracy maps | 2–3 weeks |
| 3 | Global models + linearization | 2–3 weeks |
| 4 | Circuit design, build, data (in parallel with 2–3); ENSO data | 2–3 weeks |
| 5 | Write and submit | 3–4 weeks |

## 9. Risks

- Novelty: a close benchmark may exist (most likely in DSR, tipping or ecology). Fallback: narrow to unstable saddle foci in chaos plus calibration.
- ENSO is short and noisy, so it can only support "consistent with". It's a supporting example.
- Learned-model training cost on 100+ systems: subsample to ~20–30 representative systems for RQ2.
- Scope creep: probing a real AI weather model is a separate paper.
