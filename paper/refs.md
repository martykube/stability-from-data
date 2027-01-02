# References tracker

One list of every work the paper cites or may cite: whether we have it, where the PDF is, and why we cite it. Started 2026-12-25 (citation-tracker card, step 1).

**Where the PDFs live (2027-01-01):** one collection on the beelink, `/data/marty/literature/` (written `literature/`
below), backed up nightly to OneDrive. Not in git: the repo is public and paywalled PDFs can't be shared there. The
repo's gitignored `refs/` is an older subset of it. New files are named `Authors-Year-short-title.pdf`.

**Status codes:**
- **have**: PDF saved; the column says where.
- **open**: free online, not saved yet.
- **need**: not found yet.
- **paywalled**: needs library access (Marty: UVA).
- **?**: probably have, but not checked against `refs/` on the beelink (unreachable 2026-12-25).

**Read:** *full* = read in full; *repro* = reproduced in this repo; *abs* = abstract or search result only.

## Our own and direct ancestors

| Work | Status | Where | Read | Why we cite it |
|---|---|---|---|---|
| Kube, Pride & Hudson (1993), Local analysis of time series from the oscillatory electrocatalytic reduction of hydrogen peroxide, *Chaos, Solitons & Fractals* 3(5), 495–507 (per Marty's Scholar profile) | have | `literature/` | full | Background: the 1993 method LQN grew from. Fresh-eyes paper, no retrospective. |
| Rico-Martinez, Krischer, Kevrekidis, Kube & Hudson (1992), Discrete- vs. continuous-time nonlinear signal processing of Cu electrodissolution data, *Chem. Eng. Comm.* 118, 25–48 | paywalled | — | abs | Integrator-embedded networks on the copper data; citation confirmed from Farber et al. 1993. |
| Farber, Lapedes, Rico-Martinez & Kevrekidis (1993), arXiv:comp-gas/9305001 | have | `literature/` | full | Network inside an integrator; recovers an unstable steady state; ancestor of neural ODEs and of our `rknet` method. |
| Rico-Martinez, Adomaitis & Kevrekidis (2000), Noninvertibility in neural networks (verify venue) | need | — | abs | Discrete-time network maps can be noninvertible: a caution for every map-based estimator. |

## Methods we compare

| Work | Status | Where | Read | Why we cite it |
|---|---|---|---|---|
| So, Ott, Schiff, Kaplan, Sauer & Grebogi (1996), *Phys. Rev. Lett.* 76, 4705 | have | `literature/` | repro | The transform estimator, a method in the benchmark. `reproductions/so-1996.md` |
| So, Ott, Sauer, Gluckman, Grebogi & Schiff (1997), *Phys. Rev. E* 55, 5398 | have | `literature/` | repro | Least-squares S, delay structure, second-order transform (a precursor of LQN). |
| Kobayashi, Nakai, Saiki & Tsutsumi (2021), *Phys. Rev. E* 104, 044215; arXiv:2102.13475 | have | `literature/` | repro | Reservoir method in the benchmark; the claim we test. `reproductions/kobayashi-2021.md` |
| Lathrop & Kostelich (1989), *Phys. Rev. A* 40, 4028 (verify) | need | — | abs | Early unstable periodic orbits from experimental data. |

## Equation-free / time-stepper (contrast, not competitors)

| Work | Status | Where | Read | Why we cite it |
|---|---|---|---|---|
| Kelley, Kevrekidis & Qiao (2004), arXiv:math/0404374 | have | `literature/` | full | Newton-Krylov around a restartable simulator; we assume a passive recording. |
| Siettos, Pantelides & Kevrekidis (2003), arXiv:math/0302040 | have | `literature/` | full | Same. |
| Siettos, Maroudas & Kevrekidis (2004), arXiv:nlin/0302005 | have | `literature/` | full | Same. |
| Tsoumanis & Siettos (2010), arXiv:1010.5119 | have | `literature/` | full | Same (not yet in the draft's list). |

## Closest related work

| Work | Status | Where | Read | Why we cite it |
|---|---|---|---|---|
| Sedler, Versteeg & Pandarinath (2023), Expressive architectures enhance interpretability of dynamics-based neural population models, arXiv:2212.03771 (accepted to *Neurons, Behavior, Data analysis and Theory*; verify) | have | `literature/` | full | **Closest precedent:** learned fixed-point eigenvalues vs analytic truth on 5 dysts systems; compared by eye, 2 model types, no error bars. |
| Versteeg, McCart, Ostrow, Zoltowski et al. (2026), Computation-through-Dynamics Toolkit, *PLoS Comput. Biol.* 22(10), e1014755 | open | PLoS | full (partly via summary) | Neighbouring benchmark (neural dynamics); scores trajectories, not fixed points or the flow field. |
| Bohner & Sahani (2018), Empirical fixed point bifurcation analysis, arXiv:1807.01486 | have | `literature/` | full | Probabilistic fixed points + Jacobians from data; maps, 2 toy systems, scored by eye. |
| Wang, Chen & Thuerey (2026), A neural operator framework for data-driven discovery of stability and receptivity in physical systems, *PNAS*, doi:10.1073/pnas.2526451123 | paywalled? (check for an arXiv version) | — | abs | **The global route as a single published pipeline:** neural emulator plus an automatic-differentiation Jacobian gives stability of equilibria and periodic orbits from data. Canonical models, fluids, climate. Need the full text: do they score eigenvalue error against truth, and do they report uncertainty? |
| Hemmer & Durstewitz (2025), True zero-shot inference of dynamical systems preserving long-term statistics (DynaMix), NeurIPS, doi:10.52202/085713-0455; code: github.com/DurstewitzLab/DynaMix-python (GPL-3.0) | have | `literature/` (arXiv:2505.13192) | abs | Pretrained dynamical-systems foundation model (an ALRNN mixture of experts) that forecasts unseen systems from context alone. **Candidate zero-shot family** (proposed 2026-12-25). |
| Gilpin (2024), Model scale versus domain knowledge in statistical forecasting of chaotic systems, *Phys. Rev. Research* (verify year and volume) | have | `literature/` (arXiv:2303.08011) | abs | Large pretrained and generic models against physics-based models on dysts. Background for the zero-shot family. |
| Gallo, Anselmi & Lazzari (2026), The dynamics of discoverability: how trajectories and priors shape equation recovery, arXiv:2607.18490 | have | `literature/` | abs | What the attractor visits limits what can be identified; supports the point that saddles are rarely visited. |
| Vrabel (2026), Structural non-identifiability and quantitative certification of nonlinear dynamics from trajectory data, preprints.org | open | — | abs | Matching trajectories can leave asymptotic properties undetermined; supports good forecasts ≠ right fixed points. |
| Lai, Bao & Gilpin (2026), Panda: a pretrained forecast model for chaotic dynamics, ICLR; arXiv:2505.13755; code: github.com/abao1999/panda (MIT) | have | `literature/` | abs | A second zero-shot model, from the dysts group; trained on 2×10⁴ evolved chaotic systems, so check whether our test systems overlap its training corpus. |
| Durstewitz, Hemmer, Hess et al. (2026), Position: a dynamical systems perspective is needed to advance time series modeling, arXiv | open | — | abs | An ally for the dynamics-first framing. |
| Herz, Pals, Durstewitz & Koppe (2026), The dynamic-probabilistic consistency gap in chaotic surrogate modeling, arXiv:2605.31547 | have | `literature/` | abs | Uncertainty in surrogate models can decouple from the local tangent dynamics (Jacobians). Bears directly on our calibration question. |
| Eisenmann, Monfared, Göring & Durstewitz (2023), Bifurcations and loss jumps in RNN training, NeurIPS; arXiv:2310.17561 | have | `literature/` | full | SCYFI: exact fixed points of trained PLRNNs; candidate global-model baseline. |
| Durstewitz (2017), *PLoS Comput. Biol.* | have | `literature/` | abs | PLRNN state-space models. |
| Sussillo & Barak (2013), *Neural Comput.* | ? | — | abs | Fixed points of trained RNNs by minimizing speed (the standard recipe). |
| Kaptanoglu, Zhang, Nicolaou, Fasel & Brunton (2023), *Nonlinear Dyn.*, doi:10.1007/s11071-023-08525-4; arXiv:2302.10787 | have | `literature/` | abs | dysts + sparse-identification benchmark; scores coefficients and forecasts, not fixed points. |
| Gilpin (2021), dysts, NeurIPS Datasets and Benchmarks | have | `literature/` (arXiv:2110.05266) | abs | The simulated systems. |
| Abbajee, Anderson, Bhamjee & Visaya (2026), arXiv 2611.35155 | have | `literature/` | abs | Reservoir periodic points vs the true map's (maps only). |
| Chen & Inubushi (2026), arXiv 2610.34471 | have | `literature/` | abs | Reservoir extrapolation of fixed-point branches and their stability. |

## Bias, uncertainty and local Jacobians

| Work | Status | Where | Read | Why we cite it |
|---|---|---|---|---|
| Kawatsu (2024), *R. Soc. Open Sci.* 11: 231795, doi:10.1098/rsos.231795 (CC BY) | have | OneDrive `Documents/stability-from-data/refs/` (`rsos.231795.pdf`) | full | S-map Jacobian bias from isotropic weighting; per-coordinate fix (LMDr). Section 5 bias discussion. |
| Miki et al. (2024/25), How to quantify interaction strengths?, arXiv:2411.09030; *Physica D* (2025, per OpenAlex) | have | `literature/` | abs | The "truth" Jacobian must be the same object the estimator estimates. |
| Cenci et al. (2018), regularized S-map | ? | — | abs | S-map Jacobian uncertainty. |
| Deyle et al. (2016), *Proc. R. Soc. B* | ? | — | abs | S-map Jacobians in ecology. |

## Stable equilibria, tipping, resilience (the neighbouring literature)

| Work | Status | Where | Read | Why we cite it |
|---|---|---|---|---|
| Weinans, Quax, van Nes & van de Leemput (2021), *Sci. Rep.* 11: 9148, doi:10.1038/s41598-021-87839-y | have | `literature/` | full | Compares 12 early-warning indicators (trend scores) on one model; template for a scenario grid and a "which method when" box. |
| Williamson & Lenton (2015), *Chaos* | ? | — | abs | Eigenvalues from fitted AR models; stable, noise-driven. |
| Barter et al. (2021), *Proc. R. Soc. A* | ? | — | abs | Jacobian from covariances; stable, noise-driven. |
| Morr et al. (2024), *Phys. Rev. Research* | ? | — | abs | Local Jacobian eigenvalues near transitions. |
| Boers (2021), *Nat. Clim. Change* | ? | — | abs | AMOC early warning: why stability from data matters. |

## Learned models: forecast skill ≠ right dynamics (motivation)

| Work | Status | Where | Read | Why we cite it |
|---|---|---|---|---|
| Klishin, Bakarji, Kutz & Manohar (2025), Statistical mechanics of dynamical system identification, *Phys. Rev. Research*, doi:10.1103/4d98-tdlp | open | APS | abs | Framing for the introduction: system identification as the larger problem; uncertainty in the low-data limit; noise-induced transitions between correct and incorrect identification. |
| Dabholkar & Barak (2025), When predict can also explain: few-shot prediction to select better neural latents, *PLoS Comput. Biol.* | open | PLoS | abs | Prediction alone doesn't select models whose inferred dynamics match the true ones (neuroscience). |
| Park, Yang & Chandramoorthy (2024), NeurIPS; arXiv:2411.06311 | have | `literature/` | full | Generalization doesn't preserve Lyapunov exponents; Jacobian matching helps. |
| Tian, Holdaway & Kleist (2026), *GRL* 53(2), doi:10.1029/2025GL119402 | ? | — | abs | ML weather models: unphysical tangent-linear sensitivities. |
| Hakim & Masanam (2024), arXiv:2309.10867 | have | `literature/` | abs | Dynamical tests of a deep-learning weather model. |
| Tsutsumi, Nakai & Saiki (2026), arXiv 2604.10550 | have | `literature/` | abs | Data-driven models rarely reconstruct negative Lyapunov exponents (Kobayashi group). |
| Shumaylov et al. (2025), arXiv:2511.08860 | have | `literature/` | abs | Discoverability from data requires chaos. |
| Pacifico et al. (2026), arXiv:2605.10613 | have | `literature/` | full (via HTML) | Optional: prescribed fixed points in neural ODEs. |
| Kang, Nguyen & Bui-Thanh (2026), arXiv:2606.01596 | have | `literature/` | full (via HTML) | Optional: Jacobian matching for chaotic dynamics. |

## Cited in the draft, added 2027-01-01

| Work | Status | Where | Read | Why we cite it |
|---|---|---|---|---|
| Brunton, Proctor & Kutz (2016), *PNAS* 113, 3932; arXiv:1509.03580 | have | `literature/` | abs | SINDy, a method in the benchmark. |
| Hegger, Kantz & Schreiber (1999), *Chaos* 9, 413; arXiv:chao-dyn/9810005 | have | `literature/` | full | TISEAN, whose `upo` is a method in the benchmark. |
| Kube (1993), PhD dissertation, University of Virginia | have | backprop-1993 repo (transcribed) | full | Background: where LQN comes from. |
| Takens (1981), *Lecture Notes in Mathematics* 898, 366 | paywalled | — | abs | Delay embedding. |
| Sauer, Yorke & Casdagli (1991), Embedology, *J. Stat. Phys.* 65, 579 | paywalled | — | abs | Delay embedding, the conditions. |
| Broomhead & King (1986), *Physica D* 20, 217 | paywalled | — | abs | Embedding by singular value decomposition. |
| Brown, Bryant & Abarbanel (1991), *Phys. Rev. A* 43, 2787 (verify) | paywalled | — | abs | Local polynomial fits for Jacobians from data. |
| Andrzejak et al. (2001), *Phys. Rev. E* 64, 061907 | paywalled | — | abs | The Bonn EEG records. |
| Weigend & Gershenfeld (eds.) (1994), *Time Series Prediction* | book | — | abs | The Santa Fe laser record. |
| Goldberger et al. (2000), PhysioNet, *Circulation* 101, e215 | open | — | abs | The ECG record's source (required citation). |
| Menne et al. (2012), GHCN-Daily, *J. Atmos. Oceanic Technol.* 29, 897 | open | — | abs | The Central Park record's source. |
| SILSO, sunspot number v2.0, Royal Observatory of Belgium | data | — | — | The sunspot record's source. |
| Hübner, Abraham & Weiss (1989); Haken (1975); Jin (1997) | need | — | — | Laser and ENSO background; verify each before citing. |

## Systems and wild data (to fill in)

Jin 1997 (recharge oscillator); Shilnikov; Sprott (jerk circuits); Lorenz 1996; Charney & DeVore 1979; laser, ECG and ENSO data sources.

## To do

- **UVA library (Marty):** Rico-Martinez et al. 1992 (Chem. Eng. Comm.); Takens 1981; Sauer, Yorke & Casdagli 1991;
  Broomhead & King 1986; Brown, Bryant & Abarbanel 1991; Andrzejak et al. 2001; Lathrop & Kostelich 1989;
  Sussillo & Barak 2013; Williamson & Lenton 2015; Barter et al. 2021; Boers 2021; Deyle et al. 2016;
  Tian, Holdaway & Kleist 2026; Wang, Chen & Thuerey 2026 (PNAS; check for an arXiv version first);
  Weigend & Gershenfeld 1994 (book: the laser chapter).
- **Need:** Rico-Martinez, Adomaitis & Kevrekidis 2000 (find the venue); Hübner et al. 1989, Haken 1975, Jin 1997.
- **Copy in:** Kawatsu 2024 from Marty's personal OneDrive into `literature/` (the publisher blocks scripted download).
- **Still open, not saved:** CtD Toolkit, Vrabel, Durstewitz et al. position paper, Klishin et al., Dabholkar & Barak,
  Goldberger, Menne, Morr, Cenci: save each when it is read in full.
