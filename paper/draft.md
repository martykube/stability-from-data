# How well can we recover unstable fixed points and their eigenvalues from time series? A ground-truth benchmark, from simulation to an open circuit

*Working draft, 2026-12-14. Target: Chaos, Solitons & Fractals.*
*Status tags: **[draft]** prose written, numbers from work done so far; **[outline]** structure only; **[TBD]** waiting on results. Numbers marked ⟨…⟩ are placeholders.*

Marty Kube, Beaver Creek Consulting, Reston, Virginia, USA (corresponding author) ⟨co-authors to confirm⟩

---

## Abstract [outline]

- **Problem:** unstable fixed points organize chaotic dynamics, but estimating their location and eigenvalues from data has no common yardstick.
- **What we built:** a benchmark scored against exact truth. It has three tiers:
  - 144 saddles and saddle-foci in 90 published chaotic flows;
  - two open-hardware chaotic circuits (a jerk circuit and a Lorenz circuit, two boards each) whose fixed points and eigenvalues are known independently of the methods, with a stated uncertainty;
  - ⟨a real-data demonstration (ENSO)⟩.
- **What we compare:** local estimators, and learned global models that are linearized after fitting.
- **Headline findings [TBD]:** where each family works, classical, fitted-modern and pretrained zero-shot; which eigenvalue is biased and why; whether reported uncertainty is calibrated; whether forecast skill predicts fixed-point accuracy.
- **Release:** code, data and hardware designs.

## 1. Introduction [draft, reframed 2026-12-15 from Marty's dictation, notes/motivation-dictated-2026-12-15.md]

### 1.1 The problem

You have a record of one quantity over time. It is irregular, it never quite repeats, and you do not have the equations. What can you say about the system that made it?

Sometimes the eye gets there first. The trajectory comes in slowly, settles, and then spirals out with growing swings. Somewhere in that quiet stretch is a fixed point: a state where the system would stay if it were placed there exactly, and which it leaves because the state is unstable. The speed and frequency of the spiral are set by the eigenvalues at that point. This paper asks how far that judgment by eye can be turned into a measurement, with an error bar, and when the record cannot support one.

### 1.2 Why it is useful

Fixed points and their eigenvalues are among the most basic facts about a dynamical system, and the eigenvalues do not depend on the coordinates used to measure it.

**They constrain models.** An experimenter who knows that a system has a fixed point with a given stability has a strict test for any proposed equations: the model must have that fixed point, with those eigenvalues. Matching the look of a time series is a much weaker test.

The same knowledge is wanted in several fields:
- **Climate tipping and resilience:** the leading eigenvalue of a stable state is estimated from noisy records (Boers 2021; Morr et al. 2024; Weinans et al. 2021).
- **Ecology:** S-map Jacobians are estimated from short series (Deyle et al. 2016).
- **Machine-learned dynamical systems:** the fixed points of a trained model are found and read as statements about the system it imitates (Sussillo & Barak 2013; Durstewitz 2017; Eisenmann et al. 2023; Kobayashi et al. 2021).
- **AI weather models:** the question there is whether a model's local linear response is physical. Pangu passes idealized dynamical tests (Hakim & Masanam 2024); GraphCast's tangent-linear and adjoint are not physical (Tian et al. 2026).

These communities rarely compare methods against a known answer. The stability-from-data literature is dominated by stable equilibria jostled by noise. Unstable fixed points that a chaotic trajectory only passes near are a harder regime. Its methods are scattered across fields, and we found no benchmark that scores them on fixed-point location, eigenvalues and stability type against exact truth (§2.3).

### 1.3 How to approach it with the tools we have

We split the problem in two. A light global scan of the reconstructed phase space proposes candidate regions. A careful local analysis then estimates the fixed point and its eigenvalues in each one, or reports that the data do not support an estimate. Most of this paper is about the second step.

We take the first step, the initial guess, as given, because in low-dimensional systems it is the easy part. Three reasons. First, the flow slows to a stop at a fixed point, so the recorded trajectory crawls wherever it passes near one, and slow stretches of the record point to candidates. Second, in a chaotic attractor of low dimension the trajectory returns close to its unstable fixed points again and again (the saddle focus of the Rössler and Lorenz systems sits where the trajectory is reinjected), so a record of a few hundred turns has many near passes to find. Third, a three-dimensional space is small: a modest record fills it densely, and a coarse scan of it costs little. Our development runs bear this out: on clean records almost all accepted candidates are real fixed points (Section X). None of these reasons survives in high dimension, with heavy noise or with few visits, and there the guess itself becomes part of the problem (Section Y, gaps).

The mathematics is not new. We re-implement competitive published methods, add a local quadratic Newton method (LQN), and compare them under criteria and data sets fixed in advance. We expect the best choice to depend on noise, record length and the type of fixed point, so the goal is guidance on which tool to use when, not a single winner.

We assume the observed behaviour is low-dimensional. The limit is data, not the mathematics: the number of close visits falls roughly exponentially with the dimension of the attractor, so a local fit soon runs out of neighbours. What matters is the dimension of the attractor, not the number of variables in the underlying system.

The comparison has three steps, each with less ground truth than the last:

1. **Crawl (simulation):** published chaotic flows with exact truth, where we control noise, sampling and record length.
2. **Walk (controlled real systems):** two open-hardware chaotic circuits, built to be clean and well characterized. Their fixed points and eigenvalues are known independently of the methods under test, with a stated uncertainty.
3. **Run (wild-type data):** records as nature supplies them, with no equations and no answer key. We borrow the term *wild type* from genetics. Here we can only make predictions that could fail, and check whether they do (§7.2).

The ordering is the argument. A run-stage claim is trusted only if the same method, with the same settings, passed crawl and walk.

**Contributions [outline]:**
- the benchmark (systems, truth, protocol, metrics), released;
- two open circuits as reusable physical ground truth;
- a cross-family comparison;
- a calibration study of reported uncertainty;
- ⟨the bias finding and its correction⟩;
- ⟨forecast skill vs local accuracy⟩.

## 2. Background [draft, partial]

### 2.1 Fixed points of flows and what data can see

For $\dot{\mathbf x} = \mathbf f(\mathbf x)$, a fixed point $\mathbf x^*$ has $\mathbf f(\mathbf x^*) = 0$, and the Jacobian $J = D\mathbf f(\mathbf x^*)$ has eigenvalues $\lambda_i$.
- **Invariance:** eigenvalues are unchanged by a smooth change of coordinates. That includes a delay embedding of a generic scalar observable, so a single measured variable in principle carries the full spectrum. The fixed point's location, in contrast, is the observed function of $\mathbf x^*$.
- **Saddle focus in 3-D:** a complex pair $\lambda_c$ and a real $\lambda_r$ of opposite sign. We report $\nu = |\mathrm{Re}\,\lambda_c| / |\lambda_r|$.
- **The data:** the trajectory visits only a neighbourhood of $\mathbf x^*$, and only along the directions the attractor occupies. How close it comes, and how long it lingers, bounds what any method can recover (§4.2).

### 2.2 Estimator families [outline]

- **Local:** fit a linear or affine model to points near the fixed point.
  - locally weighted regression (S-map);
  - local DMD with total least squares;
  - affine fixed-point iteration (§3.1);
  - delay coordinates, with the diagonal constraint.
- **Global:** fit a model to the whole record, find its fixed points (Newton), and linearize (autodiff).
  - E-SINDy and weak SINDy;
  - neural ODE;
  - reservoir computer;
  - PLRNN.
- **Zero-shot (adopted 2026-12-25; a core family):** a pretrained dynamical-systems foundation model (DynaMix; Panda optional) that is given a record as context and never trained on it; fixed points and Jacobians taken from the map it generates. One representative, with an equal-effort budget. Report test systems in and out of its training corpus separately.
- **Uncertainty:** bootstrap for local methods; ensembles for global ones.

### 2.3 Related work [draft, to finish in Phase 0]

| Area | Work | Why it is not this benchmark |
|---|---|---|
| Benchmarks | Kaptanoglu et al. (2023) | Uses the dysts chaos database to benchmark sparse identification, scored on coefficients and forecasts, not fixed-point stability. |
| Benchmarks | Versteeg et al. (2026), CtDToolkit | Benchmark for models of neural-population dynamics; scores inferred trajectories, not fixed points or the flow field, and shows fixed points only qualitatively. |
| Method comparisons | Weinans et al. (2021) | Compare twelve indicators of critical slowing down ahead of a fold or transcritical bifurcation of a stable equilibrium, on one model, by whether each indicator trends the right way; no eigenvalue is estimated. |
| Stable equilibria | Williamson & Lenton (2015); Barter et al. (2021) | Estimate eigenvalues or Jacobians of stable equilibria driven by noise. |
| Learned models | Sedler et al. (2023) | The closest precedent: compare the fixed-point eigenvalues of two kinds of sequential autoencoder with the analytic truth on five dysts systems, by eye, with no uncertainty and no focus on unstable points. |
| Learned models | Kobayashi et al. (2021) | Analyse the fixed points of a reservoir model of Lorenz, one system and no uncertainty. |
| Learned models | Wang, Chen & Thuerey (2026) | A neural emulator plus an automatic-differentiation Jacobian gives stability of equilibria and orbits from data: the global route as one pipeline, demonstrated on its own examples; [check: error against exact truth? uncertainty?]. |
| Learned models | Eisenmann et al. (2023) | Find all fixed points and cycles of PLRNNs, with evaluation centred on attractor geometry. |
| Uncertainty | Cenci et al. (2018) | Quantify S-map Jacobian uncertainty in ecology. |

**Estimating unstable fixed points and orbits from chaotic data is an old problem.** We benchmark the existing methods; we don't claim to have invented local estimation.
- Lathrop & Kostelich (1989) characterized an experimental attractor by its unstable periodic orbits.
- So et al. (1996, 1997) transform the data with locally estimated dynamics so that it concentrates on unstable periodic orbits, and they recover those orbits' linear stability from experimental series. They checked significance against surrogate data. The 1997 paper (§II G) also gives a *second-order* transform, which keeps the quadratic term of the local dynamics and so enlarges the usable neighbourhood of a fixed point. They work it out and show it for a one-dimensional map without added noise, and note that higher orders can be fitted from neighbours in general. LQN rests on the same idea, applied to flows in several dimensions by Newton iteration rather than by a density peak.

**Closest claim to test.** Kobayashi et al. (2021) report that a reservoir-computing model of Lorenz and Rössler recovers unstable fixed points and their eigenvalues closely, and state in general that such characteristics are reconstructed much more precisely by the model than directly from training data. Their fixed-point tables (II and IV) compare the model with the true system only; they give no estimate made directly from the training data. Their eigenvalues also come from a global cubic polynomial fitted to the model's output, and both test systems are exactly quadratic. The direct comparison is therefore still open, and we make it across 90 systems and two physical circuits.

**Integrator-embedded networks.** Rico-Martinez, Krischer, Kevrekidis, Kube and Hudson (1992) compared discrete- and continuous-time network models of copper electrodissolution data (Chem. Eng. Comm. 118, 25–48). Farber, Lapedes, Rico-Martinez and Kevrekidis (1993) trained a network inside an explicit or implicit integrator, so that the model is an ODE vector field rather than a delay map, and then ran bifurcation analysis on it; on a van der Pol-type oscillator the model recovered the unstable steady state at the origin with both eigenvalues positive. This is the earliest version we know of the "learn the system, then analyse the model" route that Kobayashi et al. (2021) take with a reservoir, and the direct ancestor of neural ODEs. Rico-Martinez, Adomaitis and Kevrekidis (2000) later showed that discrete-time network maps fitted to time series can be noninvertible, and so qualitatively wrong even when the one-step error is small, which bears on every map-based estimator here. The same group's equation-free methods (Kelley, Kevrekidis and Qiao 2004; Siettos et al. 2003, 2004) find unstable fixed points by Newton-Krylov iteration around a simulator that can be restarted from any state; we assume instead a single passive recording, so those methods are a contrast, not a competitor.

**Bias of local Jacobians.** Kawatsu (2024) shows that S-map Jacobians are systematically biased: the Jacobian changes at different rates along different coordinates, so the region where a linear fit holds is stretched, while the S-map weights neighbours the same in every direction. A per-coordinate weighting (LMDr) reduces the bias, least so for continuous-time systems with observation noise. His scores are correlations with the true Jacobian along trajectories, not errors at fixed points. Our local estimators also use neighbourhoods that are the same in every direction, so this bears directly on the eigenvalue bias in §5.

**Learned models.** Forecast skill does not guarantee correct invariants: Park et al. (2024) show that generalization does not preserve Lyapunov exponents and that Jacobian matching helps. Learned models can also get the stability wrong where data near the fixed point are sparse (arXiv:2212.03771).

**Experimental circuits.** We found no study that estimates saddle-focus eigenvalues from measured circuit data and scores them against the values implied by the components.

Details are in `notes/lit-phase0-2026-12-14.md` and `notes/lit-relevance-2026-12-25.md`; the reference tracker is `paper/refs.md`. Full reads done (So et al. and Kobayashi et al. also reproduced); 2025–26 forward citations checked through OpenAlex. **Still to do:** a Google Scholar cross-check of the forward citations.

### 2.4 Which methods we compare, and why [draft, 2026-12-16]

We chose by three rules: the method must give both the fixed point and its eigenvalues from data alone, it must represent a distinct idea, and it must be published well enough to reproduce. We do not claim these are the best published methods; testing that is the purpose of the benchmark.

| Method | The idea it represents | Why this one |
|---|---|---|
| So et al. (1996, 1997) | Transform the data so that it piles up on fixed points | The classic method made for unstable points, with a significance test built in |
| Kobayashi et al. (2021) | Learn a model of the whole system, then analyse the model | The strongest recent claim: that a reservoir model gives fixed points and eigenvalues much better than the training data do directly |
| Straight-line local fit | Fit the dynamics near the point | The simplest choice, close to the 1993 method; everything must beat it |
| LQN (§3.2) | The same, allowing for curvature | Our extension |
| Reservoir denoising, then LQN | Combine a global and a local method | Suggested by our own results: the reservoir was better under noise, LQN without it |
| Integrator-embedded network (Rico-Martinez, Kevrekidis and co-workers, 1992-1993) | Learn the vector field itself, by training a network inside a Runge-Kutta step, then analyse it | The original neural-network route to fixed points and their stability from experimental data (copper electrodissolution, with the author as co-author); the ancestor of today's neural ODEs, and close in spirit to the 1993 method |

## 3. Methods [outline, one estimator drafted]

### 3.1 Affine fixed-point iteration (baseline) [draft]

1. Start from a guess $\mathbf c$.
2. Take the $k$ samples nearest $\mathbf c$, with derivatives from central differences.
3. Fit $\dot{\mathbf x} \approx A\mathbf x + \mathbf b$ by least squares.
4. Set $\mathbf c \leftarrow -A^{-1}\mathbf b$ and repeat until it stops moving.
5. Report $\mathbf c$ and $\mathrm{eig}(A)$.

This is the simplest consistent local estimator, and every other local method is measured against it. Known weaknesses, already visible in the smoke test (§5):
- **Errors in variables:** the noise sits in the regressors, which biases the fit.
- **Curvature:** the local fit picks up nonlinearity, more the wider the neighbourhood.
- **Nearest neighbours from one pass:** at fine sampling, the nearest neighbours all come from a single pass of the trajectory, which makes the fit ill-conditioned.

### 3.2 Local Quadratic Newton, and where it came from [draft, 2026-12-16]

LQN grew out of a method in the author's dissertation (Kube 1993, ch. 6 ⟨Marty: does Kube, Pride & Hudson 1993 describe the same method? if so cite both⟩), one change at a time. Each change answered a specific failure.

| Step | What changed | Why |
|---|---|---|
| 1993 | For a trial fixed point on the diagonal of delay space, fit a *linear* map to its neighbours, and search for the trial point with the smallest prediction error. The constraint was the dissertation's addition to Broomhead & King | Locating the point, not only characterizing it |
| 1 | Fit an intercept too. The fit then says where the zero is, so solve for it and repeat | The 1993 error curve jumps as neighbours enter and leave, has false minima, and needed a starting guess by eye |
| 2 | Smooth the derivatives, and take only one neighbour per pass | At fine sampling, differences amplify noise, and the nearest neighbours all come from a single pass |
| 3 | Add the second-order terms | On clean data small neighbourhoods beat large ones, which pointed to curvature. Adding it raised full recovery from 28 % to 74 % of benchmark points ⟨clean data; rerun after the 2026-12-16 fix⟩ |
| 4 | Count an answer only if the search settles near data, and count how many starts agree | Curved fits invent fixed points in empty space |

The parts are not new. Brown, Bryant & Abarbanel (1991) fitted local polynomial maps above first order and took the linear term as the Jacobian, to get better Lyapunov exponents from a time series ⟨from search summaries; read the paper⟩. That is the same remedy for the same problem, used along the whole orbit instead of at a fixed point. The TISEAN package (Hegger, Kantz & Schreiber 1999) searches a smooth local model for unstable periodic orbits from many starts. We added the curvature term because our own tests pointed to it, and found these precedents afterwards. ⟨Our first search found no earlier use of a local quadratic velocity fit inside a Newton search for fixed points of flows; finish the search before claiming it.⟩

Keeping the second-order term is not a new idea: So et al. (1997, §II G) did so for their transform in one dimension. What we add is its use inside a Newton search, for flows in several dimensions, tested against known answers.

### 3.3 Other local estimators [outline]
- the So et al. (1996/97) local-dynamics transform
- S-map, plus Kawatsu's (2024) manifold-distance weighting
- local DMD/TLS
- the delay-coordinate variant with the diagonal constraint
- neighbourhoods drawn across passes

### 3.4 Global models and linearization [outline]
- the Kobayashi reservoir (§2.4)
- the integrator-embedded network (Farber et al. 1993): a small network $\mathbf g_\theta$ trained so that one Runge-Kutta step of $\dot{\mathbf x} = \mathbf g_\theta(\mathbf x)$ reproduces the next sample; fixed points by Newton on $\mathbf g_\theta$ from many starts, eigenvalues from its Jacobian by automatic differentiation; ensembles for uncertainty; same equal-effort tuning on the development systems as every other method
- the four model families
- the shared fixed-point search and Jacobian
- the forecast-skill metric

### 3.5 Uncertainty [outline]
- bootstrap and ensembles
- coverage of nominal 90 % intervals

## 4. The benchmark [draft]

**Three kinds of data, three levels of knowledge.** For any system the answer (where the fixed points are, and their eigenvalues) can be known at three levels: (1) from its equations; (2) from those equations with their coefficients fitted to the system itself; (3) estimated from a recording alone, by a method that does not know the equations. Level 3 is what every method in this paper does. The three kinds of data differ in which of the other levels exist:

| Data | Level 1: equations | Level 2: fitted to the system | Level 3: estimate from the recording |
|---|---|---|---|
| Simulations (4.1) | exact | the same as level 1 | tested |
| Circuit boards (4.4) | derived from the circuit | measured on each board | tested |
| Wild data (7.2) | none | none | the only level |

Simulations test the methods against a perfect answer key, with noise we choose. In the circuits the gap between levels 1 and 2 is the experiment: real parts, offsets and unmodelled effects, yet the answer key is measured on each board rather than assumed. Wild data have only level 3, so their predictions are written down before the data are opened. The circuits are the bridge: real hardware, like wild data, with a known answer, like simulations.

### 4.1 Simulated systems and exact truth [draft]

**Source:** the dysts collection of published chaotic flows (v1.0).
- 222 systems in all.
- 43 periodically forced systems are excluded: they have no fixed points.
- 4 failed numerically, leaving 175 autonomous flows.

**Finding the fixed points**, for each flow:
1. Integrate onto the attractor.
2. Start a root finder from the origin, the attractor mean, 120 attractor samples, and 80 points in the attractor's bounding box enlarged 2×.
3. Accept roots with scaled residual below $10^{-8}$.
4. Deduplicate.
5. Compute eigenvalues from the Jacobian.

**Jacobian check:** we check each system's analytic Jacobian against central differences.
- For three systems (DengLoladze, DoubleScrollJerk, DynasticCycle) the library's analytic Jacobian disagrees at one fixed point each.
- There we use finite differences.
- DoubleScrollJerk is non-smooth, so the disagreement there may be the finite difference's fault; we check it by hand.

**Result** ⟨add a figure: fixed points per system, and the distance distribution⟩:
- Fixed points per system range from 0 (23 systems) to 202. Systems with continua of equilibria give dozens of points, all non-hyperbolic.
- Across all systems: 392 saddle-foci, 113 saddles, 321 non-hyperbolic points, and a few stable or unstable nodes and foci.

**Benchmark set:** the hyperbolic saddles and saddle-foci that the attractor comes within 0.5 attractor standard deviations of, in systems with 1–8 fixed points, all of them hyperbolic.
- **144 fixed points in 90 systems:** 123 saddle-foci and 21 saddles.
- 108 of them have $\nu < 1$.
- Hand-picked additions: ⟨a jerk/ACT system with tunable $\nu$ crossing 1; Lorenz-96; the ENSO recharge oscillator; a Charney–DeVore blocking model⟩.

### 4.2 Observation protocol [draft]

Each dataset is one integration of the flow, with knobs set per dataset:
- **Observation:** the full state, or one variable for delay embedding.
- **Measurement noise:** 0–5 % of each channel's standard deviation.
- **Sampling:** 5–100 samples per characteristic period.
- **Length:** $10^2$–$10^5$ periods.
- **Seeds:** several, perturbing the initial condition.

The first 20 periods are discarded as transient. Times are in the flow's own units, so eigenvalues compare directly.

**Distance to attractor:** each truth record carries the distance from the fixed point to the nearest attractor sample. This is the "how close does the data come" covariate for RQ1.

### 4.3 Metrics [draft]

- **Location error:** distance to the true fixed point, in units of attractor standard deviation per channel.
- **Eigenvalue error:** relative error per eigenvalue, paired one-to-one so that the sum of squared distances is smallest. Reported separately for $\lambda_r$, $\mathrm{Re}\,\lambda_c$ and $\mathrm{Im}\,\lambda_c$.
- **Stability-type accuracy:** whether the signs of the real parts are right.
- **Interval coverage.**
- **Failure rate:** no convergence, or convergence to the wrong fixed point.
- **Forecast skill (RQ2).**
- **Cost.**

### 4.4 The circuit: a physical system with known truth [draft]

**Equation.** The circuit realizes the piecewise-linear jerk system
$$\dddot x = -A\,\ddot x - \dot x + |x| - 1$$
in time units of $RC = 100\,\mathrm{k\Omega} \times 47\,\mathrm{nF} = 4.7$ ms. It uses three inverting integrators and a precision half-wave rectifier, with $|x| = 2\max(x,0) - x$, which keeps the circuit exactly piecewise-linear.

**Fixed points:** $x^* = \pm 1$, $\dot x = \ddot x = 0$.
- The attractor winds around $x^* = -1$.
- There the characteristic polynomial is $\lambda^3 + A\lambda^2 + \lambda + 1 = 0$.
- At $A = 0.625$ (mux channel 4) the roots, in units of $1/RC$, are $\lambda_{c} = 0.110 \pm 1.083i$ and $\lambda_r = -0.844$, giving $\nu = 0.13$ and a rotation of about 37 Hz.
- An 8-channel multiplexer selects $A$ from 0.571 to 0.833 through 0.1 % resistors, so the eigenvalues can be swept unattended.

**Truth with error bars.**
- **Part tolerances:** resistors are 0.1 % thin film and capacitors 1 % C0G. We propagate per-integrator time constants by Monte Carlo. With nominal 1 % capacitors, the 95 % band on $\mathrm{Re}\,\lambda_c$ is ±2.3–3.4 %. $\mathrm{Re}\,\lambda_c$ is the most sensitive quantity: about 2 %/% to $C_3$, $R_6$ and $R_2$.
- **On-board calibration:** analog switches disconnect the feedback and let each integrator ramp on a 2.5 V reference. The ramp slopes give each time constant independently of the chaotic data. Calibrated this way, the truth band narrows to about ±0.7 %.
- **ADC errors:** gain and offset errors in the ADC are a change of coordinates, which leaves the eigenvalues unchanged. Only the time base matters, and that comes from a crystal (tens of ppm).

**Hardware.**
- 4-layer board, 100 × 70 mm; 5 boards assembled.
- Op-amps: OPA4171.
- The −3.9 V rail comes from an on-board charge pump; the whole board is powered over USB.
- Data acquisition: a Raspberry Pi Pico 2 samples the three integrator outputs through level shifters. Its ADC runs round-robin at 480 kS/s and is block-averaged to 5 kS/s per channel. Switch changes are timestamped to the sample.

**Simulation check.** A SPICE simulation of the full netlist (behavioural op-amps, real diode models) reproduces the chaotic attractor, peak spacing 29.5 ms. A Monte Carlo of 150 virtual boards puts 95–97 % of them chaotic on the main settings, with no escapes.

**Bench protocol.**
- 10 calibration ramps per board.
- Runs: 5 per setting × 8 settings × 5 boards, each 60 s at 5 kS/s (about 2,200 rotations).
- Design files, firmware and capture software are released under CERN-OHL-S and MIT.

⟨Figure: board photo or render, and the one-signal/two-views figure.⟩

## 5. Results I: local estimators [TBD]

Plan:
- **Accuracy maps:** error against noise × samples per period × record length × distance to attractor × $\nu$.
- **Breakdown regime:** where each local method breaks down.
- **The biased eigenvalue:** its mechanism, and a correction.

*All scores below are DEVELOPMENT scores. Sweeps 1-3 and the predictor ran on all 90 systems, before 31 of them (52 fixed points) were held out on 2026-12-15 (`bench/truth/split.csv`); so the held-out systems were seen by those early sweeps, which led to the quadratic fit, and the split protects only the choices made after it. Everything since uses the 59 development systems (92 fixed points), and the learned-model and delay-embedding comparisons use their 55 three-dimensional systems (86 fixed points), since the pretrained model and the frozen embedding (m = 3) are three-dimensional. Final numbers come from the held-out systems, the new-parameter systems and the circuits (`notes/evaluation-plan.md`).*

*Preliminary results (sweep 2, 2026-12-15; two seeds, untuned estimators; see `notes/results-sweep2-2026-12-15.md` and `results/fig-sweep2.png`):*

1. **Local estimators recover the full spectrum for a minority of fixed points.** Across the 144 benchmark points, at most 38 % have every eigenvalue within 10 % without noise, 17 % at 1 % noise, and 8 % at 3 %.
2. **Neighbourhood size trades curvature bias against noise variance.** Small neighbourhoods win on clean data (38 % vs 29 %), large ones under noise (17 % vs 10 % at 1 %). This motivates an adaptive choice.
3. **Fine sampling amplifies noise through finite differences.** Savitzky–Golay derivatives largely remove the effect.
4. **For saddle-foci, the real eigenvalue is consistently harder than the complex pair.** Its median error is 1.6–2.0× the complex pair's at every noise level, the same in both seeds. ⟨Mechanism to test: thin neighbourhoods along the fast stable direction, plus curvature.⟩
5. **Error rises with stiffness**, the spread of eigenvalue magnitudes.
6. **Curvature is the dominant clean-data error, and a local quadratic fit removes it** (sweep 3, 3 seeds). Every eigenvalue lands within 10 % for 74 % of fixed points, vs 28 % for the affine fit: +42 pp, 95 % CI [+33, +52], bootstrap over systems. Median errors are 1 % (real) and 0.4 % (complex). The real/complex asymmetry survives the correction. **Qualification:** 44 of the 90 systems have exactly quadratic vector fields, where this fit has no truncation bias. Split by class, recovery is 90 % vs 30 % (affine) on quadratic systems, and about 54 % vs 20 % (cubic) and 33 % (higher-order or non-polynomial) on the rest. The gain is +56 pp [42, 69] for quadratic and **+29 pp [17, 42]** for non-quadratic systems. Report the split, never the pooled number alone.
7. **Under 1 % noise the correction no longer helps significantly** (+3.6 pp, CI [−2.9, +10.5]), and the real eigenvalue stays at 27–45 % error.
8. **Unfiltered local estimators report many spurious fixed points** (precision 0.28–0.76). Requiring a point to be reached from ≥ 3 of 40 starts lifts precision to 0.74–0.96. The benchmark therefore scores precision as well as accuracy.

## 6. Results II: learned global models [TBD]

Plan:
- **Skill vs accuracy:** forecast skill against fixed-point and eigenvalue accuracy, over many trained models.
- **Hypothesis:** the two are only weakly correlated.
- **Failure modes:** spurious fixed points, missed ones, and right location with wrong stability.

## 7. Results III: the circuit, and real data [TBD]

### 7.1 The circuit [TBD]

Each method gets the same data as on the simulated systems, X alone or (X, YM, Z), and is scored against the calibrated truth band, by board and by setting. The key questions:
- Do the simulation conclusions survive real noise, drift and quantization?
- Do the intervals still cover?

### 7.2 Wild-type data [TBD]

There is no answer key, so each claim faces four checks, fixed before the final run:
1. **Surrogates:** the method should find nothing in scrambled records that keep the spectrum but not the dynamics.
2. **Split record:** estimates from the two halves should agree within their error bars.
3. **Predict, then look:** a fixed point and eigenvalues estimated from one part predict the growth rate and frequency of later close passes in the held-back part.
4. **Outside knowledge:** comparison with independent published evidence about the system.

Data: the Santa Fe laser record, a human ECG and ENSO, chosen to run from likely easy to likely hard. The choice and our prediction for each were written down before the method was run on any of them, and all three are reported whatever happens. "The data cannot say" is a valid result.

⟨Predictions, to be fixed before the freeze: laser = should work (low-dimensional, Lorenz-like; check the published dimension); ECG = uncertain; ENSO = likely to fail (short, noisy, few visits).⟩

Niño 3.4 SST plus warm-water volume (monthly, since 1980), compared with recharge-oscillator and LIM eigenvalues in the literature. EKG and weather applications are left for follow-on work (§8).

## 8. Discussion [outline]

- **Practical guidance:** which method, at what noise and sampling, and how much data.
- **What the bias means:** for published stability estimates.
- **Validating learned emulators:** fixed-point checks as a test for weather and climate emulators.
- **Pretraining for local stability (the next paper):** pretrain a dynamical-systems model ourselves, aimed at fixed points: oversample trajectories near saddles, add a loss on Jacobians and eigenvalues (the simulated systems have exact ones), and test on held-out systems and the circuits. This paper's zero-shot results set the baseline and show where it fails.
- **Limitations:**
  - low dimension: mostly 3-D, few 4–10-D;
  - hyperbolic points only;
  - one circuit topology.
- **The run stage:** EKG and weather applications built on this benchmark.

## Use of AI [draft, 2026-12-16; check the wording against the journal's current policy]

The author used Claude (Anthropic), an AI assistant, throughout. Reviewing the 1993 method, it proposed steps 1–4 of §3.2, wrote the code, ran the benchmarks and drafted text. The author set the question, the scope and the thesis, chose the methods, and reviewed the results ⟨confirm: LQN notebook, So, Kobayashi⟩. The author takes responsibility for the content. An AI system cannot be an author.

## Data and code availability [draft]

- **Code:** benchmark code, truth tables and estimators in ⟨repository⟩.
- **Circuit:** KiCad design, Gerbers, BOM, firmware and capture software under CERN-OHL-S-2.0 and MIT.
- **Data:** circuit recordings in ⟨Zenodo DOI⟩.

## References [to complete in Phase 0; check every entry]

- Barter, E. et al. (2021). A closed form for Jacobian reconstruction from time series. *Proc. R. Soc. A.*
- Boers, N. (2021). Observation-based early-warning signals for a collapse of the Atlantic Meridional Overturning Circulation. *Nat. Clim. Change.*
- Bohner, G. & Sahani, M. (2018). Empirical fixed point bifurcation analysis. arXiv:1807.01486.
- Cenci, S. et al. (2018). Regularized S-map for inference and forecasting.
- Deyle, E. R. et al. (2016). Tracking and forecasting ecosystem interactions in real time. *Proc. R. Soc. B.*
- Durstewitz, D. (2017). A state space approach for piecewise-linear recurrent neural networks. *PLoS Comput. Biol.*
- Eisenmann, L. et al. (2023). Bifurcations and loss jumps in RNN training. *NeurIPS.*
- Farber, R., Lapedes, A., Rico-Martinez, R. & Kevrekidis, I. G. (1993). Identification of continuous-time dynamical systems: neural network based algorithms and parallel implementation. arXiv:comp-gas/9305001.
- Gilpin, W. (2021). Chaos as an interpretable benchmark for forecasting and data-driven modelling. *NeurIPS Datasets and Benchmarks.* (dysts)
- Hakim, G. & Masanam, S. (2024). Dynamical tests of a deep-learning weather prediction model. arXiv:2309.10867.
- Kaptanoglu, A. A., Zhang, L., Nicolaou, Z. G., Fasel, U. & Brunton, S. L. (2023). Benchmarking sparse system identification with low-dimensional chaos. *Nonlinear Dyn.* doi:10.1007/s11071-023-08525-4.
- Kobayashi, M. U., Nakai, K., Saiki, Y. & Tsutsumi, N. (2021). Dynamical system analysis of a data-driven model constructed by reservoir computing. *Phys. Rev. E* 104, 044215.
- Morr, A. et al. (2024). Anticipating critical transitions in multidimensional systems driven by time- and state-dependent noise. *Phys. Rev. Research.*
- Rico-Martinez, R., Krischer, K., Kevrekidis, I. G., Kube, M. C. & Hudson, J. L. (1992). Discrete- vs. continuous-time nonlinear signal processing of Cu electrodissolution data. *Chem. Eng. Comm.* 118, 25–48. (Confirmed from the reference list of Farber et al. 1993.)
- Rico-Martinez, R., Adomaitis, R. A. & Kevrekidis, I. G. (2000). Noninvertibility in neural networks. [verify venue]
- Kelley, C. T., Kevrekidis, I. G. & Qiao, L. (2004). Newton-Krylov solvers for time-steppers. arXiv:math/0404374.
- Kube, M. C. (1993). *Neural Network Modeling of Copper Electrodissolution.* PhD dissertation, Chemical Engineering, University of Virginia.
- Siettos, C. I., Pantelides, C. C. & Kevrekidis, I. G. (2003). Enabling dynamic process simulators to perform alternative tasks: a time-stepper based toolkit. arXiv:math/0302040.
- Siettos, C. I., Maroudas, D. & Kevrekidis, I. G. (2004). Coarse bifurcation diagrams via microscopic simulators: a state-feedback control-based approach. arXiv:nlin/0302005.
- Sussillo, D. & Barak, O. (2013). Opening the black box: low-dimensional dynamics in high-dimensional recurrent neural networks. *Neural Comput.*
- Tian, X., Holdaway, D. & Kleist, D. (2026). Evaluating machine learning weather models for data assimilation: fundamental limitations in tangent linear and adjoint properties. *Geophys. Res. Lett.* 53(2). doi:10.1029/2025GL119402.
- Sedler, A. R., Versteeg, C. & Pandarinath, C. (2023). Expressive architectures enhance interpretability of dynamics-based neural population models. *Neurons, Behavior, Data analysis and Theory* [verify volume]. arXiv:2212.03771.
- Versteeg, C., McCart, J., Ostrow, M., Zoltowski, D. M. et al. (2026). Computation-through-Dynamics Toolkit: simulated datasets and quality metrics for dynamical models of neural activity. *PLoS Comput. Biol.* 22(10), e1014755. doi:10.1371/journal.pcbi.1014755.
- Weinans, E., Quax, R., van Nes, E. H. & van de Leemput, I. A. (2021). Evaluating the performance of multivariate indicators of resilience loss. *Sci. Rep.* 11, 9148. doi:10.1038/s41598-021-87839-y.
- Williamson, M. S. & Lenton, T. M. (2015). Detection of bifurcations in noisy coupled systems from multiple time series. *Chaos.*
- Kawatsu, K. (2024). Local-manifold-distance-based regression: an estimation method for quantifying dynamic biological interactions with empirical time series. *R. Soc. Open Sci.* 11, 231795. doi:10.1098/rsos.231795.
- Lathrop, D. P. & Kostelich, E. J. (1989). Characterization of an experimental strange attractor by periodic orbits. *Phys. Rev. A* 40, 4028. [verify]
- Park, J., Yang, N. T. & Chandramoorthy, N. (2024). When are dynamical systems learned from time series data statistically accurate? *NeurIPS.*
- So, P., Ott, E., Schiff, S. J., Kaplan, D. T., Sauer, T. & Grebogi, C. (1996). Detecting unstable periodic orbits in chaotic experimental data. *Phys. Rev. Lett.* 76, 4705.
- So, P., Ott, E., Sauer, T., Gluckman, B. J., Grebogi, C. & Schiff, S. J. (1997). Extracting unstable periodic orbits from chaotic time series data. *Phys. Rev. E* 55, 5398.
- ⟨Jin 1997, recharge oscillator; Shilnikov; Sprott jerk circuits; Lorenz 1996; Charney & DeVore 1979⟩
