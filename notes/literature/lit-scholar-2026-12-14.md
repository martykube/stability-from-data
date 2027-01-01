# Google Scholar novelty pass, 2026-12-14

Queries (since 2015–16): benchmark fixed points + eigenvalues from time series with ground truth; Jacobian eigenvalues of an unstable fixed point from noisy series; fixed-point stability from neural ODE / SINDy / reservoir models vs ground truth; saddle-focus eigenvalues from experimental series; UQ of equilibrium stability; learned-model Jacobian accuracy vs forecast skill; data-driven stability + dysts; PLRNN fixed points; Jacobian estimation method comparisons.

Verdict: **no direct competitor found.** The closest work, by community:

| Work | Cites | Relation |
|---|---|---|
| Weinans et al. 2021, "Evaluating the performance of multivariate indicators of resilience loss" (Sci Rep) | 61 | Compares methods for the leading eigenvalue, but for **stable** equilibria near tipping. Closest "method comparison". |
| Williamson & Lenton 2015, "Detection of bifurcations in noisy coupled systems from multiple time series" (Chaos) | 46 | Eigenvalues from fitted AR models; stable, noise-driven. |
| Barter et al. 2021, "A closed form for Jacobian reconstruction from time series…" (Proc R Soc A) | 25 | Jacobian from covariances; stable, noise-driven. |
| Morr, Riechers, Gorjão & Boers 2024, "Anticipating critical transitions in multidimensional systems…" (PRR); Morr et al. 2024 "Detection of approaching critical transitions…" | 25 / 61 | Local Jacobian eigenvalues near transitions. |
| Kobayashi, Nakai, Saiki & Tsutsumi 2021, "Dynamical system analysis of a data-driven model constructed by reservoir computing" | 47 | Fixed points + eigenvalues of an RC model of Lorenz; **single system**, no UQ. |
| Bohner & Sahani 2018, "Empirical fixed point bifurcation analysis" | 5 | Fixed points/bifurcations from data; read it. |
| Durstewitz 2017 (PLRNN state space), Eisenmann et al. 2023 "Bifurcations and loss jumps in RNN training" (SCYFI), Brenner et al. 2022 dendritic PLRNN | 98 / 38 / 78 | DSR community: exact fixed points of trained PLRNNs; evaluated mainly on attractor geometry. Natural baseline model. |
| Kaptanoglu et al. 2023, "Benchmarking sparse system identification with low-dimensional chaos" | n/a | dysts + SINDy benchmark; scored on coefficients and forecasts, **not fixed-point stability**. Closest "benchmark". |
| Kaptanoglu et al. 2021, "Promoting global stability in data-driven models of quadratic nonlinear dynamics"; Peng 2023, "Local stability guarantees for data-driven quadratically nonlinear models" | – / 3 | Stability **constraints** on SINDy models, not estimation accuracy. |
| Cenci et al. 2018, UQ of biotic interactions (regularized S-map) | 23 | S-map Jacobian uncertainty, ecology. |
| Eisen et al. 2026, "Characterizing control between interacting subsystems with deep Jacobian…" | 7 | Deep Jacobian estimation; check. |

Takeaway for positioning: the stability-from-data literature is dominated by **stable equilibria + noise** (tipping, resilience). **Unstable fixed points in chaotic/oscillatory data, scored across method families against exact truth with calibrated uncertainty,** did not turn up.

To do in Phase 0: forward citations of Kaptanoglu 2023, Weinans 2021, Kobayashi 2021, Eisenmann 2023, Barter 2021; read Bohner & Sahani 2018 and Eisen 2026.
