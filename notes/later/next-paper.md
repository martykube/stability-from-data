# Next time (not this paper)

Parking lot. Nothing here gets worked on before the first draft (2027-01-29).

- **Unstable periodic orbits:** find the longer loops as well as the fixed points (So et al. 1997, section III). With enough of them, estimate dimension, Lyapunov exponents and entropy, which links our local results to the global picture.
- **Periodic systems:** stability of a limit cycle. For now the scanner only labels these records "not our case".
- **Full Shilnikov analysis:** this paper only reports near-returns.
- **Adjustable noise on the circuit boards.** For now, add noise to clean recordings afterwards.
- **More learned models** (neural ODEs and others) and **Lorenz-96**.
- **More wild-type data:** weather, longer ECG studies, the 1993 copper data if it ever turns up.
- **Lorenz board,** if working boards miss the Jan 18 cutoff.
- **Rossler board (Marty, 2026-12-16).** Completes the pair Kobayashi et al. use (Lorenz and Rossler). Only one product term (x z), so one multiplier instead of two; much of the Lorenz board should carry over. Also links to Marty's 1993 work, which used Rossler data.

- **Noise-driven steady records** (decided out, 2026-12-21): a stable fixed point kicked by random forcing; the scanner should label it "not our case".
- **Stubborn eigenvalues** (Marty, 2026-12-16): what is the limit on recovering a strongly contracting eigenvalue from data? The trajectory spends almost no time off the sheet, so noise and smoothing hide that direction. Is there a bound, given noise, sampling rate and record length, below which no method can do it? This paper only reports where we fail; the bound is the next one.

- **Online edition** (Marty, 2026-12-16): after the traditional paper, maybe a web version where the text, figures and running notebooks are one thing. The paper comes first. The notebooks already in the repo are the starting material.
  - With short videos: a common person's explanation of local stability analysis (Marty). Possible pieces: the satellite picture (position arrow, velocity arrow), runners in lanes, the guess walking in to the fixed point, and the circuits running on a scope.

## TISEAN Fortran patch (binned 2026-12-17, Marty)
A Fortran fix for the robustness problems found in the first code review, written in FORTRAN 77 and built with f2c/fort77 only. Details are kept outside this public repository until the maintainers say how they want them reported (issue DynamicsAndNeuralSystems/tisean#3). Upstream: PR #2.
- **Board blog posts** (Marty, 2026-12-21): the jerk and Lorenz boards each deserve a post (unboxing and first-power footage). After the first draft.

## The initial guess in high dimension (Marty, 2026-12-26)

Paper 1 assumes the fixed point's initial guess, because in low dimension it is easy. In high dimension nobody knows how to make it: slow stretches drown in noise, near passes are rare, and the space is too big to scan. A candidate idea for the next paper: let a pretrained model make the guess. DynaMix is built from piecewise-linear RNN experts, and the fixed points of such a network can be found exactly (SCYFI, Eisenmann et al. 2023), so a pretrained model fitted in context to a record could propose candidates for free, and a local method could then refine them on the data. Paper 1's zero-shot runs will show whether the model's fixed points land anywhere near the true ones in low dimension, the first evidence for or against.

## CHIPS (Marty, 2026-12-26; scope creep, cucumber)

**C**ontrastive **H**amiltonian, **I**mage, **P**hase-space and **S**ymbolic pretraining: CLIP for dynamical systems (named after the TV show; also, the boards are made of chips). Each training example pairs a system's time series (phase space) with its equations (symbolic), a picture (phase portrait or plot) and a text description, fixed points and eigenvalues included. Contrastive training puts a recording near its own equations in a shared space, so a wild time series could be asked for its nearest equations and their saddle. Data: unlimited simulated pairs with exact answers, plus board-farm pairs with real noise and known equations.

**CHIPS prior art, first look (2026-12-26, two web searches, abstracts unread; verify before citing):** none found combining all four (time series, equations, images, text) with stability. Closest: SymTime, series-symbol contrastive pretraining of a time-series foundation model (arXiv 2502.15466, 2510.08445); a CLIP-style trimodal alignment of time series, plots and text (arXiv 2602.19367); PICL, contrastive pretraining across PDEs (arXiv 2401.16327); contrastive cartography of trajectories (Romeo et al., PRX Life 2025; arXiv 2502.09628); trajectory-to-equation transformers NSODE (arXiv 2307.12617), ODEFormer, FIM-ODE (arXiv 2602.08733). The gap CHIPS would fill: stability (fixed points, eigenvalues) as part of the paired description, and real-noise pairs from boards.

## Synthetic chaotic systems as unlimited benchmark truth (2026-12-26, cucumber)

Panda's skew-product systems (about 2 x 10^4, evolved from 129 founders) have known equations, so their fixed points and eigenvalues can be computed exactly: a nearly unlimited supply of benchmark systems with ground truth. Paper 2.

## Self-training with pretrained teachers, anchored to truth (2026-12-26, cucumber)

The OWLv2 recipe (Minderer et al. 2023: a pretrained model pseudo-labels a huge pool, a student trains on it, scale beats label noise) applied to dynamics: DynaMix/Panda label fixed points and eigenvalues on thousands of systems or recordings, a student trains on them. Catch, seen on Lorenz on Dec 26: self-training averages out noise, not bias; DynaMix called an unstable spiral damped, and more pseudo-labels would make that confidently wrong. Anchor it: score teachers on paper 1's benchmark, keep pseudo-labels only where a teacher is shown right, check students on the circuit boards.

## Data-center Chaos Rack (2026-12-26, cucumber)

For CHIPS-scale circuit data: a 19-inch rackmount version of martykube/chaos-rack: 3U card-cage shelves, redundant low-voltage power, Ethernet per shelf instead of USB, a shared sample clock across shelves (V2 backplane), remote management. After paper 1 and after the desk-top rack is built and tested.

## Distil stability: the kite-detector recipe (Marty, 2026-12-26)
Marty's precedent: a kite detector labelled by OWLv2 (expensive, general), then a much cheaper YOLO trained on those labels did the job. Paper 2 version: exact truth on synthetic systems (no teacher error) plus classical-pipeline labels with error bars on real records -> train a small model that reads fixed points and eigenvalues straight off a record. Motivation from paper 1: DynaMix, trained only to forecast, forecasts well but recovers stability poorly (type right ~35 %, eigenvalues median 21 % off via the trajectory readout), so stability has to be the training target. Caveat: on real data the student inherits the classical teacher's bias; score it against exact truth (paper 1's benchmark) as the referee.

**Refinement (Marty, 2026-12-26): pretrained backbone + stability head.** Keep the naive forecasting model (DynaMix or our own) as the feature extractor and put a small stability head on top: a classifier for stability type, a regressor for eigenvalues, trained on exact synthetic labels. Two steps, cheapest first: (1) a frozen-backbone probe (does the forecaster's internal state already encode stability? DynaMix's trajectory readout finding ~37 % of points says there is some signal); (2) if the probe is weak, fine-tune with a stability loss. Marty: "that is gonna work, and if not yet, we make it work for paper 2."

## dysts in analog: a big board farm (Marty, 2026-12-28)

Grows the Chaos Rack above into a benchmark of its own: many of the dysts systems built as analog boards (op-amp integrators, multipliers and diode nonlinearities, as the jerk and Lorenz boards), fully assembled at JLC, run in a farm with the pi5/bench-sync setup. Answers paper 1's main hardware weakness, "two boards are two systems": breadth in hardware, each system with a calculated and calibrated answer key and real noise. Rev 2 (Rössler board, noise-injection channel) is the first step. Which dysts systems are buildable is a question in itself: smooth polynomial right-hand sides map to multipliers; |x|, sign and piecewise-linear terms to diodes and comparators; anything else needs a function approximation.
