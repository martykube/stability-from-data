# Relevance check, 2026-12-25 (x1prime session)

Marty's question: after the "getting to know the problem" phase, is finishing the current approach (ground-truth benchmark of unstable fixed points + eigenvalues across method families, crawl/walk/run) still current and worth it?

Method: full reads of the closest papers not yet read in depth (So et al. and Kobayashi et al. were already read and reproduced; see so-kobayashi-vs-papers-2026-12-16.md). Reads were done by fetching arXiv HTML; where noted, parts rest on a fetch-tool summary, not verbatim text. Google Scholar forward-citation pass: NOT DONE YET (Claude in Chrome not connected on x1prime).

## Scope and status discussion (Marty, 2026-12-25)

- **Two goals, one paper.** Fixing the 1993 LQN work was the starting motivation; it led to "what can I do with this problem using modern methods and approaches", which became the current benchmark: evaluate methods across datasets and assess their performance ruthlessly against exact truth. Marty is happy with that approach. The 1993 work stays background and a citation (the Dec 14 "fresh eyes, no retrospective" decision stands).
- **No new reproduction-style side project** (nothing like the TISEAN history/reproduction papers) for LQN or the 1993 work.
- **Why this check:** after a long "getting to know the problem" phase (literature, reproductions, LQN step by step, k rule, Kevrekidis network), take stock and make sure finishing with the current approach is worth it, and that the work is current, not 1993-relevant only.
- **Outcome:** the gap holds and the field's direction makes it more timely (details below). Finish with the current approach.
- **Bench rig change (Marty):** the jerk and Lorenz boards have arrived (expected 2026-12-25). Plan: boards on a powered USB hub into a Raspberry Pi 5 with a large plug-in SSD, in the basement, on Tailscale; set up Sunday 2026-12-27. This replaces "powered USB hub into beelink; Pi 5 only if the bench moves" in scope-and-schedule.md item 6. Notes for the bench plan: the Pico 2 does the timing (crystal), so the Pi only logs serial (~30 kB/s per board); official 27 W supply for the Pi and a powered hub for the boards; record a quiet-input noise-floor run in the new location; interleave calibration ramps with runs to catch temperature drift; sync data off the Pi with checksums (the Pi must not hold the only copy); it can log locally if the LAN/Tailscale is down.

## Verdict so far

**The gap still holds.** None of the papers read today scores unstable fixed points and their eigenvalues across method families against exact truth with calibrated uncertainty. One paper (Sedler et al.) comes closest and must be cited prominently; it changes the wording of the novelty claim, not the claim.

## Papers read

| Paper | What it does | Overlap | Action |
|---|---|---|---|
| **Sedler, Versteeg & Pandarinath**, "Expressive architectures enhance interpretability of dynamics-based neural population models", arXiv:2212.03771 (v4 2023; comment: accepted to *Neurons, Behavior, Data analysis and Theory*, verify volume/DOI) | GRU vs neural-ODE sequential autoencoders on Arneodo, Rössler, Lorenz, Mackey-Glass, MacArthur (**dysts**), observed as Poisson spikes. Finds learned fixed points by minimizing the vector-field norm, compares their Jacobian eigenvalues with the **analytic truth** (qualitatively, complex-plane plots). Lorenz central point and a distant Rössler point missed by all models. "Best reconstruction is not guaranteed to capture the true dynamics." | **Partly: the closest precedent.** Learned fixed-point eigenvalues vs exact truth on dysts systems. Not unstable-specific, no local/So/reservoir methods, qualitative scoring, no UQ, 5 systems. | Cite in 2.3 as the closest precedent; soften any "first to score learned fixed-point eigenvalues against truth" wording to the full combination. Adopt their fixed-point search recipe for the learned models; their missed far-away points support our distance-to-data covariate. |
| **Bohner & Sahani**, "Empirical fixed point bifurcation analysis", arXiv:1807.01486 (2018; submitted to ICML 2018, no publication found; no code) | GP model of a noisy discrete map with fixed points + Jacobians as parameters; stable and unstable points; ARD picks the number of points. Tested on a pitchfork map and a mutual-inhibition map; evaluation qualitative, from figures. | Partly. Right target (fixed points + Jacobians, unstable included, probabilistic) but maps only, one method, two toy systems, no error metrics, no calibration. | Cite as closest probabilistic prior work. Low value as a numerical baseline (no code, maps). Pitchfork map is a cheap sanity test. |
| **Eisenmann, Monfared, Göring & Durstewitz**, "Bifurcations and loss jumps in RNN training", arXiv:2310.17561 (NeurIPS 2023, verify) | SCYFI: exact search for all fixed points and cycles of a trained piecewise-linear RNN, with stability. Validated analytically on one 2-D PLRNN; no comparison of a model trained on data with the true system. | Partly. Exact for the learned model only; no true-system scoring, no UQ. | Already in 2.3. Candidate "learn a global model, then find its fixed points" baseline (PLRNN + SCYFI); code reportedly github.com/DurstewitzLab/SCYFI (verify). |
| **Park, Yang & Chandramoorthy**, "When are dynamical systems learned from time series data statistically accurate?", arXiv:2411.06311 (NeurIPS 2024) | Neural ODEs (MLP, ResNet, FNO) trained with MSE vs Jacobian matching; scored on Wasserstein distance to the physical measure and Lyapunov spectra. Lorenz: MSE model gets the stable LE wrong. "Generalization does not imply statistical accuracy and preservation of dynamical invariants." | No. No fixed points or eigenvalues. | Cite for motivation (low test error ≠ right dynamics). Jacobian matching needs true derivatives, so it would be a privileged-information variant only. |
| **Pacifico et al.**, "Exact Fixed-Point Constraints in Neural-ODEs", arXiv:2605.10613 (2026, preprint) | Builds known fixed points into a neural ODE exactly. One 2-D Lotka-Volterra system. | No. Fixed points are prescribed, not recovered. | Optional cite. |
| **Kang, Nguyen & Bui-Thanh**, "Second-order consistency for learning chaotic dynamics via randomized Jacobian matching", arXiv:2606.01596 (2026, preprint) | Jacobian matching at perturbed states; Lorenz-63 and Lorenz-96; Lyapunov spectra and Jacobian/Hessian errors along trajectories. "Second-order supervision improves on-attractor accuracy but does not by itself prevent catastrophic failures." | No. No fixed points scored. | Optional cite for motivation. |
| Miki et al., "How to quantify interaction strengths?", arXiv:2411.09030 (2024, abstract only) | Ecology: the S-map "interaction Jacobian" and the parametric Jacobian used as truth are different objects. | Low. | Lesson worth keeping: check that the truth quantity is the same object the estimator estimates. |

## Forward citations, 2025-26 (OpenAlex, 2026-12-25)

Google Scholar returned a CAPTCHA ("unusual traffic"), so this pass used the OpenAlex API (`filter=cites:<id>,from_publication_date:2025-01-01`). OpenAlex covers journals and arXiv well but is not identical to Scholar; a Scholar pass by hand would still be a useful cross-check.

Seed papers and 2025+ citing works: Kobayashi 2021 (21), Kaptanoglu 2023 (50), Weinans 2021 (33; DOI is 10.1038/s41598-021-87839-y), Eisenmann 2023 (24), Sedler 2022/23 (13), Kawatsu 2024 (7), Bohner & Sahani 2018 (1). 148 unique works. Screened all titles; read abstracts of the 11 closest.

**No competitor found.** Nothing benchmarks unstable fixed points + eigenvalues across method families with exact truth and calibrated uncertainty. The closest:

| Paper | What it does | Overlap |
|---|---|---|
| Versteeg, McCart, Ostrow, Zoltowski et al., "Computation-through-Dynamics Toolkit", *PLoS Comput Biol* 22(10) e1014755 (2026) | Neuroscience benchmark: synthetic task-trained RNN datasets + metrics for models that infer neural dynamics (LFADS, GRU, NODE, LDS). Metrics are on latent trajectories (state R², DSA, Lyapunov spectrum); fixed points only shown qualitatively; no uncertainty. Authors: metrics are "computed on inferred latent trajectories and firing rates rather than on the inferred flow field directly." | **No** on our claim, but it is the neighbouring benchmark (same lab as Sedler). Cite in 2.3; their admitted gap (no flow-field / fixed-point metric) is exactly ours. |
| Abbajee, Anderson, Bhamjee & Visaya, "Error Bounds and Periodic-Point Approximation in Autonomous Echo State Networks", arXiv 2611.35155 (2026) | Bounds on reservoir multistep error; periodic points of the trained reservoir vs the true map's, logistic, Hénon, discretized Lorenz, 50 reservoirs each. Matches every true periodic point of period ≤ 4 for the maps. | Partly: reservoir only, maps, periodic points rather than eigenvalues. Cite next to Kobayashi. |
| Chen & Inubushi, "Extrapolating learned dynamics across bifurcations based on generalized synchronization", arXiv 2610.34471 (2026) | Reservoir readouts combined to reconstruct unseen fixed-point branches and their stability (scalar normal forms) and Lorenz beyond Hopf. | Partly: one method, extrapolation in parameter, not estimation accuracy across methods. |
| Tsutsumi, Nakai & Saiki, "Geometric structure of ideal data-driven dynamical model using RfR method", arXiv 2604.10550 (2026) | Kobayashi group follow-up: data-driven models "rarely reconstruct negative Lyapunov exponents"; studies what an "ideal model" needs. | No (Lyapunov, not fixed points). Supports our motivation; worth a look before citing Kobayashi's claim. |
| Shumaylov et al., "When is a System Discoverable from Data? Discovery Requires Chaos", arXiv 2511.08860 (2025) | Models can fit trajectories yet not be the system; chaos is what makes systems discoverable. | No. Motivation. |
| Morr, Kuehn & Datseris, "Computing resilience measures in dynamical systems", *Chaos* (2026), 10.1063/5.0303938 | Framework for resilience measures, beyond local linear stability. | No (model-based, not from data). |

Other 2026 titles worth a glance later (no abstract in OpenAlex): Li et al., "Gaussian process-based dynamic eigenvalues as early warning signals for neuronal firing activity", *CSF* (2026), 10.1016/j.chaos.2026.119213 (same journal as our target); Sisodia & Jalan, "Finite-time Lyapunov signatures of dynamical regimes in reservoir models", *EPJ B* (2026); Zhang & Wang, "Variational integration for robust data-driven inference of noisy and unstable dynamical systems", *Nonlinear Dyn.* (2026).

**Reading of the field:** the neighbouring communities (neural-population dynamics, reservoir computing, sparse identification) are all moving toward "does the learned model have the right dynamics, not just the right forecast?" Each scores it inside its own family and mostly through trajectories or Lyapunov spectra. A cross-family, fixed-point-level benchmark with exact truth and calibrated uncertainty is still open, and the field's direction makes it more timely, not less.

## Not read (blocked)

- **Kawatsu 2024** (R. Soc. Open Sci., 10.1098/rsos.231795): publisher returned 403 to the fetcher. Needs Chrome or a saved PDF. Still important: it is the S-map Jacobian bias paper our §5 bias discussion leans on.
- **Weinans et al. 2021** (Sci. Rep.): nature.com returned 503 (site-side, retry later).

## Still to do for the relevance check

1. ~~Forward citations~~ done via OpenAlex (above). Optional: repeat on Google Scholar by hand as a cross-check (Scholar CAPTCHAs automated browsing).
2. Read Kawatsu 2024 and Weinans 2021.
3. ~~Ask someone in the field early.~~ **Decided (Marty, 2026-12-25): no early question to Ramiro.** Contact him with a finished-looking package around the first draft (Jan 29), for credibility. Prepare the "Ramiro package" alongside the draft.
   - Ramiro Rico-Martínez (OpenAlex, 2026-12-25): Tecnológico Nacional de México / Instituto Tecnológico de Celaya; 18 works since 2018, 2-4 a year, latest 2026. Current work is applied chemical engineering, much of it neural-network dynamic models (solar dryers 2022-24, ruminal fermentation 2026), plus a 2020 *Ecological Modelling* paper on resilience. Active, still using networks for dynamic modelling, no longer publishing nonlinear-dynamics theory.
   - Publishing without a university affiliation is possible (independent researcher or Beaver Creek Consulting); see the chat of 2026-12-25 and decide later whether any co-author is warranted.
