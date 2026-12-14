# Proposal: Fixed points and their stability from data, then and now

*Working title:* **"Recovering unstable fixed points and their eigenvalues from time series: a benchmark of local and learned-model methods, 30 years after a saddle-focus analysis"**

Target journal: *Chaos, Solitons & Fractals* (same venue as Kube, Pride & Hudson 1993, 3(5):495–507).
Alternates: *Chaos* (AIP), *Physical Review E*, *Physica D*, *Nonlinear Dynamics*.

Status: draft plan, 2026-12-14. Literature search is a first pass (web search, not a database search). Claims about gaps are "not found yet", not "doesn't exist".

---

## 1. The pitch, in one paragraph

You have a time series and, sometimes, a model. Where are the system's unstable fixed points, and what are their eigenvalues? The 1993 paper answered this for one experiment with a local method: delay embedding, a fixed point constrained to the diagonal, and a local linear fit. Today the same question shows up under new names. People studying tipping points estimate a dominant eigenvalue as it heads to zero. Climate scientists fit linear inverse models to ENSO data and read off decay rates and periods. ML researchers find the fixed points of trained networks. Weather scientists ask whether GraphCast's linearization is physical, and recent work says it isn't. What's missing is a common, honest benchmark: many systems whose fixed points and Jacobians are known analytically, with noise and sampling like an experiment, scoring both direct local methods and "fit a global model, then linearize" methods, with calibrated error bars. **Your pitch fits exactly: take a system with an analytic model, simulate or measure data, estimate the fixed point and eigenvalues from data alone, and compare with the analytic answer.**

## 2. Is anyone interested? (relevance)

Short answer: **the 1993 method itself had little uptake (8 citations on Scholar), but the problem is active in four communities, and they don't talk to each other much.** That gap is the opportunity.

| Community | How they ask the question | Representative work |
|---|---|---|
| Nonlinear time-series analysis (classic) | Locate fixed points and periodic orbits in embedded data; local Jacobians | Broomhead & King; So, Ott, Sauer, Gluckman, Grebogi & Schiff (UPOs from experimental data, 1996–97) |
| Ecology / empirical dynamic modeling | S-map local Jacobians and eigenvalues from short, noisy series | Deyle et al. 2016 (Proc R Soc B); Kawatsu 2024 (S-map Jacobian bias); 2025 S-map vs DMD comparison |
| Climate: tipping points | Critical slowing down = leading eigenvalue → 0, estimated from data | Boers 2021 (AMOC restoring rate); Ben-Yami et al. 2024 (uncertainties too large to predict tipping); local-Jacobian estimators for multi-D systems (arXiv 2308.16773) |
| Climate: ENSO / LIM | Fit dx/dt = Ax to data; eigenmodes = decay rates + periods | Penland & Sardeshmukh 1995; Vimont et al. 2022 (cyclostationary LIM) |
| ML-learned dynamics | Fit a neural ODE, reservoir computer or SINDy model; find fixed points by Newton; compare Jacobians | Sussillo & Barak 2013; Kobayashi et al. 2021 (reservoir model of Lorenz reproduces fixed points and eigenvalues); "When are dynamical systems learned from time series statistically accurate?" (2024: low test error ≠ right Jacobian); Jacobian-matching training (2025–26) |
| AI weather models | Is the learned model's linear response physical? | Hakim & Masanam 2024 (Pangu passes idealized dynamical tests); Tian et al. 2026 GRL (GraphCast tangent-linear and adjoint sensitivities are unphysical); long-rollout stability benchmark (2026) |
| Atmosphere regimes | Blocking as an unstable fixed point (saddle) of the midlatitude flow | Faranda et al. (blocking as a saddle point in reanalysis data) |

**The weather tie-in is real and current.** The central question in AI weather, "does a model with good forecast scores have the right local dynamics?", is the 1993 question asked of a 37-million-parameter network. Our benchmark can test it on systems where the truth is known, which you can't do with the real atmosphere.

## 3. Research questions

- **RQ1. Local methods, done right.** Modernize the 1993 method and measure it: automated fixed-point search (affine fixed-point iteration in place of the hand-steered 1-D search), total least squares or noise-corrected regression in place of ordinary least squares, Gavish–Donoho rank selection in place of the 2× rule, and bootstrap error bars. Where does it work and where does it fail? Variables: noise level, sampling rate, saddle index ν = Re λ_c/|λ_r|, ratio of time scales, data length. Already known from the Rössler bench: the complex pair comes out accurate, |λ_r| is biased high, and E(x_s) has 49 local minima.
- **RQ2. Global learned models, then linearize.** Fit E-SINDy, a neural ODE and a reservoir computer to the same data. Find fixed points by Newton and eigenvalues by autodiff. Compare with RQ1 and the truth. **Hypothesis:** forecast skill and local-stability accuracy are only weakly correlated, the low-dimensional analogue of the GraphCast tangent-linear result.
- **RQ3. Calibration.** Do the error bars cover the truth at the nominal rate (e.g. 90 % intervals contain the true eigenvalue about 90 % of the time)? Few papers in any of the communities above check this.
- **RQ4. Real data.** (a) An electronic circuit with a known saddle focus. (b) ENSO, a climate system with a published analytic reduced model.

## 4. Data

**Simulated, known answers (the backbone).**
- `dysts` (Gilpin, NeurIPS 2021): 130+ published chaotic ODEs with code. We compute fixed points and Jacobians symbolically or numerically, which gives exact ground truth. Select the systems with a saddle focus (the 1993 case), plus saddles and spirals.
- Hand-picked: Rössler (already built), a jerk/ACT system tuned to ν ≈ 0.8–1.2 (the experiment's regime), Lorenz-63, and a Shilnikov homoclinic system.
- Weather/climate toys: Lorenz-96 (the standard AI-weather testbed), the ENSO recharge oscillator (Jin 1997; analytic eigenvalues are a damped or unstable oscillation), and a low-order blocking model (Charney–DeVore type, with known unstable steady states).
- A "1993 replica": a model tuned to the H2O2 experiment's numbers (saddle focus, Im λ_c ≈ 430–470 rad/s, ν ≈ 0.8–1.2, 1 kHz sampling), so the old results can be re-judged.

**Experimental.**
- **Build a circuit.** A Chua or jerk circuit has an analytic model from its component values, a saddle focus, and costs about $30 in parts. You're already set up for soldering, so this gives us experimental data with a model to compare against. That's exactly your pitch, done end to end. Recommended.
- **Public circuit data:** Zenodo records from Minati and colleagues, single-transistor chaotic oscillators with SPICE models (e.g. 10.5281/zenodo.14586009, 10.5281/zenodo.22857591).
- **Electrochemical:** no public repository found. Ask István Kiss (Saint Louis University, former Hudson-group member) for archived data. Sheldon Pride may know whether the H2O2 data survive (unlikely).
- **Climate, real:** Niño 3.4 SST plus warm water volume (NOAA, public, monthly since 1980). Compare our eigenvalue estimates with the recharge-oscillator and LIM literature.

## 5. Methods to compare

| Family | Methods |
|---|---|
| Local (1993 line) | Broomhead–King + diagonal constraint (1993, automated); modern affine fixed-point iteration + TLS + bootstrap; S-map Jacobian; windowed DMD/HAVOK |
| Global equation discovery | E-SINDy / weak SINDy, with ensemble-based uncertainty |
| Global learned surrogates | Neural ODE (diffrax/torchdiffeq); reservoir computer; optional time-series foundation model as an "AI weather model" stand-in |
| Then, for every global model | Newton for fixed points, autodiff for the Jacobian, eigenvalues with bootstrap/ensemble spread |

Metrics: fixed-point location error; eigenvalue error (relative, separately for λ_r, Re λ_c, Im λ_c); stability-type classification accuracy; interval coverage; failure rate; plus forecast skill, to test RQ2's hypothesis.

## 6. Paper outline (CSF format, ~20–25 pages)

1. Introduction: one question, four communities; the 1993 saddle-focus analysis; AI weather models and the "right answer for the right reason" problem.
2. Background: fixed points of flows and delay maps (the diagonal constraint); classic local methods; learned-model linearization.
3. The 1993 method, revisited: what it did, three weak spots, and the modernized version (affine iteration, TLS, rank selection, bootstrap).
4. Benchmark: systems, ground truth, noise and sampling protocol, metrics. Released as open code.
5. Results I: local methods. Accuracy maps against noise, sampling and ν; why |λ_r| is biased (curvature + errors-in-variables) and a correction.
6. Results II: learned models. Forecast skill versus Jacobian accuracy.
7. Results III: experiments. The circuit (truth from components); ENSO (comparison with the recharge oscillator and LIM).
8. Re-judging 1993: the H2O2 replica; which 1993 conclusions survive (Im λ_c trend, saddle-focus type) and which don't (|λ_r| magnitude); the saddle-index crossing of 1 near the visual change.
9. Discussion: guidance for practitioners; implications for validating AI weather and climate emulators.

## 7. What's new, honestly

- A cross-community benchmark with **exact ground truth** and **calibration checks** for fixed-point stability from data. Not found in this first search; needs a proper Scopus/Scholar check before we claim it.
- A direct test of "good forecasts ≠ good local dynamics" on systems where the truth is known.
- A bias analysis and correction for the stable real eigenvalue, the number every method we've tried gets wrong.
- A worked experimental case with an independent analytic answer (the circuit).
- The 30-year retrospective makes a good story, but **it isn't the contribution.** Reviewers will want items 1–4.

## 8. Plan and effort (part-time, mini PC is enough)

| Phase | Work | Rough time |
|---|---|---|
| 0 | Buy and read the 1993 paper; proper literature search (Scholar forward citations of Broomhead–King, So et al., Kobayashi 2021, Tian 2026) | 1 week |
| 1 | Benchmark harness: dysts systems + truth, noise and sampling protocol | 1–2 weeks |
| 2 | Local methods (1993 automated + modern), accuracy maps | 2–3 weeks |
| 3 | Global models (E-SINDy, neural ODE, reservoir) | 2–3 weeks |
| 4 | Circuit build + data; ENSO data | 2 weeks (parallel) |
| 5 | Write; contact Sheldon Pride (and ask John Hudson's view if possible); submit | 3–4 weeks |

About 3 months part-time. No GPU needed; the largest models are small neural ODEs.

## 9. Risks

- **Novelty:** someone may have already published this benchmark (most likely candidates: the S-map/ecology or tipping-point community). Mitigation: the Phase 0 search, then narrow to the saddle-focus and learned-model angle if needed.
- **ENSO is noisy and short** (~45 years monthly). It may only support "consistent with", not a sharp test. It's a supporting example, not the core.
- **Journal fit:** CSF publishes a lot of ML-plus-chaos work and is the natural home. If reviewers find it too applied, *Chaos* (AIP) is the alternate.
- **Scope creep:** probing a real AI weather model (GraphCast tangent linear) would be a different, bigger paper. Cite it and keep it as future work.

## 10. Sources (first pass)

- Kube, Pride & Hudson (1993), Chaos Solitons Fractals 3(5):495, doi:10.1016/0960-0779(93)90001-H
- So et al., Extracting unstable periodic orbits from chaotic time series data: https://data.zhenzhi.com/details/1/894984010 ; Detecting UPOs in chaotic experimental data: https://www.researchgate.net/publication/13229890_Detecting_Unstable_Periodic_Orbits_in_Chaotic_Experimental_Data
- Deyle et al. 2016, S-map Jacobians: https://pmc.ncbi.nlm.nih.gov/articles/PMC4721089 ; Kawatsu 2024: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11288672/ ; S-map vs DMD (2025): https://arxiv.org/pdf/2506.23946
- Local Jacobian near tipping (2023): https://arxiv.org/pdf/2308.16773 ; Ben-Yami et al. 2024: https://publications.pik-potsdam.de/pubman/item/item_30214_1/component/file_30215/Ben-Yami_2024_sciadv.adl4841.pdf
- Penland & Sardeshmukh 1995: https://psl.noaa.gov/psd1/pubs/1995/details/penland_01abs.html ; Vimont et al. 2022: https://atmos.uw.edu/~david/Vimont_etal_2022.pdf
- Sussillo & Barak 2013: https://barak.net.technion.ac.il/files/2012/11/sussillo_barak-neco.pdf ; Kobayashi et al. 2021: https://arxiv.org/abs/2102.13475
- Learned dynamics, statistical accuracy and Jacobians (2024): https://arxiv.org/html/2411.06311v2 ; Jacobian matching (2026): https://arxiv.org/pdf/2606.01596
- Hakim & Masanam 2024: https://arxiv.org/abs/2309.10867 ; Tian et al. 2026 GRL: https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2025GL119402 ; long-rollout benchmark: https://arxiv.org/html/2605.30184
- Faranda et al., blocking as an unstable fixed point: https://hal.archives-ouvertes.fr/hal-01136648/file/Farandaetal_Blocking_rev1409.pdf
- Gilpin, dysts: https://arxiv.org/pdf/2110.05266 ; E-SINDy: https://arxiv.org/pdf/2111.10992
- Circuit data (Zenodo): https://zenodo.org/records/14586009 , https://zenodo.org/records/22857591
