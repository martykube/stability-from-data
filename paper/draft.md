# Unstable fixed points from one measured signal: a benchmark

Marty Kube, Beaver Creek Consulting, Reston, Virginia, USA ⟨co-authors to confirm⟩

*Release candidate (`v1.0.0-rc1`): the freeze and the scored run are pending; until `v1.0.0`, conclusions are from development and the stated predictions.*

---

## Abstract

Unstable fixed points and their eigenvalues organise chaotic dynamics, and in an experiment they are usually wanted
from one measured signal. How well they can be recovered has no common yardstick. We built one: a benchmark scored
against known answers at three levels of realism, each with less ground truth than the last. 90 published chaotic
flows (144 saddle and saddle-focus fixed points) give exact truth. Two open-hardware chaotic circuits, a jerk circuit
and a Lorenz circuit with two boards each, give real noise and drift, with an answer key fitted to each board's own
recordings; the circuit algebra predicts it, and the keys are bounded per board type (jerk within 1 %; Lorenz growth
rate within 0.016, about 20 %, other eigenvalues within 1 %). Seven wild records, from a laser to
epileptic EEG and bond yields, have no answer key. There a candidate counts only if it beats surrogate records and
agrees between the record's two halves, and the test is honesty: a method should answer where the record supports it
and decline everywhere else. Thirteen methods from four families (local fits, fitted global models, reservoir
computing, pretrained forecasters) were tuned on development systems only, frozen, and run once, from the full state
where it exists and from one signal through a frozen delay embedding. The full state shows the best a method can do;
the gap to one signal is the price of a single measurement. Every expected result was written down before the run,
with a stated probability, so our own predictions are scored alongside the methods. ⟨Headline results TBD:
development puts the best full-state methods near half the fixed points with every eigenvalue within 10 %, one signal
near one in eight, and pretrained forecasters near none.⟩ Code, data with its chain of custody, and hardware designs
are released.

## 1. Introduction

### 1.1 The question

You have a record of one quantity over time. It is irregular, it never quite repeats, and you do not have the
equations. Somewhere in it the trajectory slows, settles, and spirals back out with growing swings: it is passing a
fixed point, a state the system would stay in if placed there exactly, and leaves because the state is unstable. The
speed and turning rate of that spiral are the fixed point's eigenvalues. **This paper asks how well a fixed point and
its eigenvalues can be recovered from one measured signal, and how we would know.**

The eigenvalues are worth having because they do not depend on the coordinates used to measure the system: a delay
embedding of one generic signal carries the full spectrum, in principle (Takens 1981; Sauer, Yorke & Casdagli 1991).
They are a strict test of any model (a proposed set of equations must reproduce the fixed point with those
eigenvalues; matching the look of a time series is a much weaker test), and the same question is asked in climate
resilience (Boers 2021), ecology (Deyle et al. 2016), learned models of neural and physical systems (Sussillo & Barak
2013; Kobayashi et al. 2021), and AI weather models, whose local linear response may or may not be physical (Hakim &
Masanam 2024; Tian et al. 2026). These communities rarely score their methods against a known answer, and we found no
benchmark that does so for unstable fixed points (§2.2).

### 1.2 Origin: an old method, rebuilt with current tools

The starting point is a method from the early 1990s. Chaotic current oscillations of a copper electrode dissolving in
acid (Hudson laboratory, University of Virginia) were modelled with neural networks (Rico-Martinez, Krischer,
Kevrekidis, Kube & Hudson 1992), and an unstable fixed point and its eigenvalues were estimated directly from the
delay-embedded current by fitting a linear map around a trial point on the diagonal of delay space (Kube 1993, ch. 6).
That is exactly the setting of this paper: one channel, a real system, no trustworthy equations. The data have not
survived; the method has.

This work rebuilt that method with current tools and practice. Each failure on known answers prompted one change
(§4.2), giving a local quadratic Newton method (LQN). A method tuned on its own examples proves little, so the
rebuild came with what the original lacked: answers known in advance, the comparable methods a reviewer would ask
about run under identical rules, and real data met with predictions written before looking.

### 1.3 Approach: full state as the ceiling, one signal as the case

Most experiments give one signal. Simulations and our circuits also give the full state, every variable, so for them
we can run each method twice: on the full state, which shows the best the method can do, and on one signal (the first
channel, through a frozen delay embedding), which is what an experimenter would have. The difference between the two is
what a single measurement costs, method by method. Wild data has only the second.

The comparison climbs three steps, each with less ground truth than the last:

1. **Crawl, simulation.** Published chaotic flows with exact truth, where we control noise.
2. **Walk, open circuits.** Two chaotic circuits, two boards each, built to be clean and well characterised. Their
   answer key is fitted to each board's own recordings, not assumed from the schematic, and it can be checked: the
   circuit algebra predicts the eigenvalues from the parts, and the fitted keys agree with it to about 1 % (one board's
   growth rate runs 3-4 % low, and we report it). How close a key is to the truth is bounded per board type: jerk
   within 1 %; Lorenz growth rate within 0.016 (about 20 %), other eigenvalues within 1 % (`data/DATASETS.md` section 2). The boards are the bridge: real hardware, like wild data, with a known
   answer, like simulations.
3. **Run, wild data.** Seven records as nature supplies them, from "should work" to "no way". No answer key: each gets
   predictions that could fail, written and signed before its data were opened.

The ordering is the argument. A claim on wild data is trusted only if the same method, with the same frozen settings,
passed the crawl and the walk. Wild data is the point of the exercise, and the test it sets is honesty more than
reach: a method must find a fixed point where the record can support one and decline everywhere else. From one signal,
and with the two checks we require, the development numbers make a miss the likely outcome even on the "should work"
rung (we give the laser a 30 % chance of passing). The no-way records test the other half, that the method never
invents an answer. A pass on the laser would be the bonus, not the claim; the first two steps exist so that a miss,
or a pass, can be believed.

### 1.4 What is fixed in advance

Every method was tuned on 59 development systems only, with one exception: LQN's quadratic form was chosen before the
split (2026-12-15), with all 90 systems in view; the new-parameter set tests it on unseen trajectories. On 2027-01-04
the methods, their settings, the data sets, the scoring and the expected results are frozen and signed
(`bench/METHODS.md`, `PROTOCOL.md`, git tag `v1.0.0`).
Each expected result carries a stated probability: most are judgments from the development results, three are
calculated by resampling the development systems. After the run they are scored as a set, a test of our own
calibration next to the test of the methods.
After that, each method runs once on the held-out systems, on 90 systems at new parameter values, on board recordings
taken after the freeze, and on the wild data. Anything changed afterwards is reported as a deviation (PROTOCOL.md, rules).

### 1.5 How the work was done

The project was run in the open and built to be rerun. Every line of code, every development result and every
decision, with its date, is in a public repository from the first day ⟨URL⟩; continuous integration reruns the checks
on every change. Settings were frozen and signed before any scored run, and the predictions for the wild data were
signed before those data were opened. Every input is pinned by hash, from the Python packages to the pretrained weights
and the downloaded data (§6.3), so the scored runs can be repeated byte for byte from the tag. An AI assistant (Claude,
Anthropic) wrote most of the code, ran the experiments and drafted text under the author's direction; the decisions,
the circuits and the responsibility are the author's. The repository's history makes that division checkable rather
than asserted.

**Contributions.**
- A benchmark for unstable fixed points from data: systems, exact truth, protocol, metrics, released.
- Two open chaotic circuits as reusable physical ground truth, with an answer key measured per board.
- A frozen, pre-registered comparison of 13 methods in four families (the Kobayashi reservoir is one method with two
  readouts, 8a and 8b in `bench/METHODS.md`), each from the full state and from one signal.
- Signed predictions on seven wild records, from easy to hopeless, each with a stated probability, reported whatever
  happens; the hopeless ones test that the methods decline rather than invent an answer.
- A complete chain of custody: every package, external model, weight file and data file pinned by hash (§6.3), in a
  public repository with the full development history.

## 2. Background

### 2.1 Fixed points, and what one signal can see

For $\dot{\mathbf x} = \mathbf f(\mathbf x)$, a fixed point has $\mathbf f(\mathbf x^*) = 0$; the eigenvalues
$\lambda_i$ of the Jacobian $D\mathbf f(\mathbf x^*)$ are unchanged by any smooth change of coordinates. A delay
embedding $(y(t), y(t-\tau), y(t-2\tau))$ of one generic observable $y$ is such a change when it is one-to-one
(Takens 1981); Sauer, Yorke & Casdagli (1991) guarantee it for embedding dimension above twice the attractor's
box-counting dimension, about 5 for the 3-D flows here. We use 3, below the guarantee, because it did best in
development (§4.1): the eigenvalues carry over where the embedding is one-to-one near the fixed point, and
self-intersections elsewhere cost neighbours, not correctness. That local condition is assumed, not verified for each
fixed point; a failure of it would show as a one-signal miss. A smoothing alternative, a long delay window reduced by
singular value decomposition (Broomhead & King 1986), was tested and did no better (§3.3).

A saddle-focus in 3-D has a complex pair $\lambda_c$ and a real $\lambda_r$ of opposite sign. The data visit only a
neighbourhood of $\mathbf x^*$, and only along the directions the attractor occupies; how close they come bounds what
any method can recover.

### 2.2 Related work

| Area | Work | Why it is not this benchmark |
|---|---|---|
| Benchmarks | Kaptanoglu et al. (2023) | sparse identification on dysts, scored on coefficients and forecasts, not fixed-point stability |
| Benchmarks | Versteeg et al. (2026), CtDToolkit | neural-population models; scores trajectories, shows fixed points only qualitatively |
| Stable equilibria | Weinans et al. (2021); Williamson & Lenton (2015); Barter et al. (2021) | stable equilibria jostled by noise, not unstable points a chaotic orbit passes |
| Learned models | Sedler et al. (2023) | closest precedent: fixed-point eigenvalues of two autoencoders against truth on five dysts systems, by eye, no uncertainty |
| Learned models | Kobayashi et al. (2021) | a reservoir model of Lorenz and Rössler recovers fixed points closely; no estimate made directly from the training data to compare with (we make it) |
| Unstable orbits from data | Lathrop & Kostelich (1989); So et al. (1996, 1997) | the classical route; we run So et al. as one of the methods |
| Integrator-embedded networks | Rico-Martinez et al. (1992); Farber et al. (1993) | learn the vector field, then analyse it: the ancestor of neural ODEs, run here as RKNet |
| Local Jacobian bias | Kawatsu (2024) | S-map Jacobians are biased by isotropic neighbourhoods; bears on every local method here |
| Forecast vs invariants | Park et al. (2024) | forecast skill does not guarantee correct invariants; our pretrained results are a case in point |

We found no study that estimates saddle-focus eigenvalues from measured circuit data and scores them against an answer
key from the circuit itself. ⟨Google Scholar cross-check of forward citations still to do.⟩

## 3. How we chose the methods

### 3.1 The rules

We started from one method, LQN, and added the methods a reviewer would ask about. Every method had to meet three
rules: (1) it gives a fixed point *and* its eigenvalues from a recording alone, without the equations; (2) it stands
for a distinct idea about how to get them; (3) it is published well enough to reproduce, or is a published model used
as released. We did not try to find the best published method; finding out which is best is what the benchmark is for.
Each method got the same budget: tuned on the development systems, by the same scoring, then frozen.

### 3.2 The four families

| Family | Idea | Methods (number in `bench/METHODS.md`) | Why these |
|---|---|---|---|
| Local fits | fit the dynamics only near the candidate point | straight-line fit (1), **LQN** (2), So et al. transform (3), TISEAN `upo` (5) | LQN is our method; the straight-line fit is the baseline everything must beat and the closest thing to the 1993 method; So et al. is the classical method built for unstable orbits in experimental data; TISEAN is the standard tool reviewers will ask about |
| Fitted global models | fit a model of the whole record, then find its fixed points and linearise it | SINDy (6), Kevrekidis integrator network, RKNet (7) | SINDy is the standard sparse-equation fit; RKNet, a network trained inside a Runge-Kutta step, is the original neural route from experimental data to stability (the copper work's sister method), and stands for neural ODEs |
| Reservoir computing | learn a surrogate from the record, read the surrogate | Kobayashi reservoir, read by LQN or SINDy (8) | the strongest recent claim: that a reservoir model gives fixed points better than the training data do directly |
| Pretrained forecasters | a model pretrained on many systems, given the record as context, never trained on it | DynaMix (10-12), Panda (13-14), restarts (15) | the newest route; two representatives of different design (an AL-RNN mixture of experts, a patched transformer), each read three ways |

**Reading a model.** A model is only as useful as the way we read fixed points off it. Global models are read directly
(Newton on the fitted vector field, eigenvalues of its Jacobian). The surrogates and forecasters were read several
ways, because the direct reading failed: the reservoir's own fixed points are wrong (2-3 % within 10 %, reported as a
negative result), and DynaMix's slow points score 0 % at every setting. Feeding a model's output to LQN (on a long free
run, on short forecasts started from the true history, or on restarts near candidate points) separates two questions:
does the model contain the stability information, and can we get it out.

### 3.3 Looked at and dropped

| Method | What happened | Why dropped |
|---|---|---|
| So et al. to locate, LQN to measure (4) | run on development systems | no gain over LQN alone (Marty, 2026-12-29) |
| Reservoir denoising, then LQN (9) | designed | already covered: the reservoir 'pieces' readout is LQN on reservoir-cleaned data (Marty, 2026-12-28) |
| Reservoir, its own fixed points | run | 2-3 % within 10 %; reported as a negative result, not a method |
| Broomhead & King embedding (SVD of a 15-delay window, to 3-5 dimensions) | swept 2026-12-30 | no better than the 3-delay rule at d = 3; at d = 4-5 the scores are a little higher (15 and 14 % against 13 % on clean data), but they pair 3 of d eigenvalues with the truth, which flatters them, and the singular values show no clear break (`results/bk_embed_sweep.txt`) |
| Koopman / DMD | considered | near a fixed point it reduces to a local linear fit, which methods 1 and 2 already are |
| Neural ODEs in general | considered | RKNet is the one representative (Marty, 2026-12-21) |
| More pretrained models | considered | two, read three ways each; scope closed (Marty, 2026-12-28) |
| S-map; local DMD with total least squares | listed in the first draft | ⟨Marty: confirm the reason⟩ both are weighted local linear fits, the same idea as method 1 |
| Kawatsu's manifold-distance weighting (LMDr) | listed | ⟨Marty: keep as a discussion point or run?⟩ it targets the isotropic-neighbourhood bias that LQN's quadratic term addresses differently |
| PLRNN | listed | ⟨Marty: confirm⟩ represented by DynaMix, whose experts are AL-RNNs from the same line of work |

### 3.4 What each family can and cannot do

| | Local fits | Fitted global models | Reservoir | Pretrained |
|---|---|---|---|---|
| Needs | many close passes of the fixed point | enough data to fit the whole attractor; a model class that fits | as global, plus a stable surrogate | context the model can read; nothing fitted |
| One signal | through the embedding; `upo` reads one signal natively | through the embedding | through the embedding | through the embedding: tested, 0-2 % (§7.1) |
| Dimension | any (3-D in the one-signal runs) | any; scored on 3-D systems | as global | 3-D (DynaMix's released model) |
| Typical failure | false points in empty space (curvature); noise in the derivatives | wrong model class; spurious roots | free runs that collapse or blow up | forecasts that look right and carry wrong stability; Panda's long forecast stops moving |
| Output | point + eigenvalues (`upo`: growth rate only) | point + eigenvalues | point + eigenvalues | point + eigenvalues |

The full method-by-data-set table, and the reason for every gap, are Tables 1-3 of `bench/METHODS.md`
⟨reproduce as Table 1 in the paper⟩.

## 4. Methods

### 4.1 Shared steps

All frozen; settings in `bench/METHODS.md`.
- **Where to look (patch detector).** Local quadratic fits from 40 starts spread over the record; a candidate needs at
  least 3 starts that agree.
- **Neighbourhood size (k rule).** k chosen so the neighbourhood reaches a target radius set by the noise level, capped
  at a fifth of the record.
- **Confidence per eigenvalue.** Scatter plus neighbourhood parts, widened by 1.5 (calibrated on development data).
- **One signal.** Delay embedding m = 3, lag 0.25 τ₀, where τ₀ is the first autocorrelation minimum. Chosen from a
  sweep of m ∈ {3, 4} × four lags (`results/embed_rule.txt`): m = 4 was slightly better on clean data (19 % vs 13 %)
  and m = 3 held up better under noise.
- **"Not our case."** Records that are steady, trending or periodic are flagged before any method runs.
- **Failures.** A crash, NaN, non-convergence or a model that blows up or collapses scores as no candidates for that
  record: every fixed point missed, never dropped, never retried.

### 4.2 LQN, and where it came from

| Step | What changed | Why |
|---|---|---|
| 1993 | fit a linear map around a trial point on the delay diagonal; search for the trial point with the smallest prediction error | locate the point, not only characterise it |
| 1 | fit an intercept, solve for the zero, repeat (Newton) | the 1993 error curve jumped as neighbours came and went, and needed a starting guess by eye |
| 2 | smoothed derivatives; one neighbour per pass | differences amplify noise; at fine sampling all nearest neighbours come from one pass |
| 3 | add the second-order terms | on clean data small neighbourhoods beat large ones, pointing to curvature; full recovery rose from 28 % to 74 % on clean data (sweep 3, all 90 systems, before the held-out split and before the 2026-12-16 settling fix; 44 of the 90 are exactly quadratic, which favours this fit, so the gain is reported by class, never pooled alone) |
| 4 | count an answer only if the search settles near data and several starts agree | curved fits invent fixed points in empty space |
| 5 | k rule, confidence, patch detector | the steps above, made automatic and calibrated |

The parts are not new: Brown, Bryant & Abarbanel (1991) used local polynomial maps for Lyapunov exponents, and So et al.
(1997, §II G) kept the second-order term in one dimension. What we add is their use inside a Newton search for fixed
points of flows, tested against known answers. ⟨Finish the prior-use search before claiming more.⟩

### 4.3 The other methods

One paragraph each in the final draft; settings are `bench/METHODS.md` section 2, rows 1-15. ⟨Write from the rows: straight-line fit;
So transform (lag 3, 60 neighbours, κ 0.03, top 8 piles); TISEAN `upo` (step 10, m 5, v 0.1, pinned build 9677d01);
SINDy (degree 3, threshold 0.01); RKNet (stride 5, width 32, 150 epochs, 3 models); Kobayashi reservoir (N 2000,
1 % training noise; readouts 'pieces' and 'free run SINDy'); DynaMix (released 3-D model, 2000 points of context, its
own preprocessing; slow points, 300-turn forecast, 1-turn pieces); Panda (panda-72M, 512 points of context; 300-turn
forecast, 0.4-turn pieces); restarts.⟩ Pretrained models get their own published preprocessing and nothing of ours.

### 4.4 Scoring

- **Found:** an estimate within 0.2 attractor standard deviations of a true fixed point.
- **Accurate:** every eigenvalue within 10 % (relative), eigenvalues paired one-to-one. The headline number is the share
  of true fixed points that are found and accurate.
- **Also reported:** stability type right, growth-rate error alone, false points per record, interval coverage, run time.
- **Ranges:** 90 % intervals from resampling whole systems, since fixed points in one system are not independent.

## 5. Data

**Three levels of knowledge.** The answer can be known from a system's equations (level 1), from those equations with
coefficients fitted to the system itself (level 2), or estimated from a recording alone (level 3), which is what every
method does.

| Data | Level 1: equations | Level 2: fitted to the system | Level 3: from the recording |
|---|---|---|---|
| Simulations | exact | same as level 1 | scored |
| Circuit boards | from the schematic | measured on each board (the answer key) | scored |
| Wild data | none | none | predictions only |

### 5.1 Simulated systems

From dysts 1.0 (Gilpin 2021), integrated with LSODA at tolerance 1e-10; the equations are the library's, the truth is
ours. Of 222 flows, 43 periodically forced and 4 numerically failing are excluded; fixed points are found from 200+
starts per system, checked against finite-difference Jacobians, and kept if hyperbolic, a saddle or saddle-focus, within
0.5 std of the attractor, in a system whose fixed points are all hyperbolic: **144 fixed points in 90 systems** (123
saddle-foci, 21 saddles).

| Set | Systems / fixed points | Use |
|---|---|---|
| Development | 59 / 92 (3-D: 55 / 86) | all tuning |
| Held out (split 2026-12-15) | 31 / 52 (3-D: 30 / 50) | scored once |
| New parameters | all 90, each parameter × U(0.9, 1.1), fixed seed; truth computed after the freeze | scored once; the cleaner test, since the held-out systems were seen by early sweeps |

Records: 100 samples a period, 400 periods, noise 0 / 1 / 3 % of each channel's std; scored runs use seeds 11, 12, 13.

### 5.2 Open circuits

Two designs, two boards each, hand-assembled, powered and logged over USB from a Raspberry Pi board farm:
- **Jerk circuit** (boards 0004, 0006): the piecewise-linear jerk $\dddot x = -A\ddot x - \dot x + |x| - 1$, time unit
  RC = 4.7 ms, A switched over 8 settings. At A = 0.625 the design eigenvalues at x* = −1 are −0.844 and 0.109 ± 1.083i.
  The answer key is the circuit equation fitted to each board's own key record (rep 0 of each setting), in raw ADC volts;
  in the clean rig both boards land within about 0.5 % of the design (0006: −0.847, 0.110 ± 1.082i; 0004: −0.840,
  0.106 ± 1.083i).
- **Lorenz circuit** (boards 1, 2): the Lorenz equations in analog, keyed from each board's on-board calibration
  (`fit_cal.py`).

Scored records are taken after the freeze, two sessions per board on different days. A rig problem found on 2026-12-30
(a ripple on the jerk boards traced to the bench location, gone after the move) is documented in data/HARDWARE.md section 5 and chaotic-jerk-circuit doc/results/ripple-and-equation-fit.md; noise
floors after the move are 0.3-2.9 mV.

### 5.3 Wild data: a ladder from "should work" to "no way"

| Rung | Record | Why on this rung | Status |
|---|---|---|---|
| Should work | Santa Fe laser A (Hübner et al.; Weigend & Gershenfeld 1994) | a far-infrared laser with Lorenz-Haken physics and measured dimension about 2 | predictions drafted (L1-L5) |
| Edge | Human ECG, MIT-BIH normal sinus rhythm 16265 | a noisy limit cycle; slow regions that are not fixed points | predictions drafted (E1-E3) |
| Edge | Sunspots, SILSO monthly, 1749 onward | the classic contested case | predictions drafted |
| Edge | Bonn epilepsy EEG (Andrzejak et al. 2001), sets A and E | the standard nonlinear-analysis EEG | downloaded by hand and hashed 2027-01-01; predictions in `results/EXPECTED_RESULTS.md` |
| No way | ENSO, Niño 3.4 monthly | about 20 cycles, noise-driven, seasonally forced | predictions drafted (N1-N2) |
| No way | New York Central Park daily temperature (GHCN-Daily) | dominated by the yearly cycle | predictions drafted |
| No way | 10-year Treasury yield, daily (Federal Reserve H.15) | noise-like | predictions drafted |

⟨A second "should work" record is still wanted: public low-dimensional laboratory recordings are rare, which is part of
why the circuits exist. The NMR laser was dropped: no public source, and it is stroboscopic map data.⟩

Each record was chosen by rule, downloaded and hashed before the freeze, and not opened until its predictions were
signed. With no answer key, a candidate counts only if it beats 19 of 20 IAAFT surrogates and the two halves of the
record agree within 0.3 std with the same stability type (`bench/wild_checks.py`; Marty, 2026-12-26). On development
systems these two checks keep 9-25 % of the true fixed points the one-signal pipeline finds and pass almost no false ones
(at most 0.02 per record; `results/wild_checks.txt`), so **a miss is the expected outcome even
where a fixed point exists**, and a pass is strong evidence. The no-way records test the other half: they should
produce nothing that passes.

## 6. Protocol, freeze and chain of custody

### 6.1 What is frozen

Methods and settings (`bench/METHODS.md`), hardware, firmware, capture and rig (`data/HARDWARE.md` sections 3-5), board
analysis rules (§5), data sets and seeds (§9), expected results (§11), wild predictions (`notes/wild-predictions.md`,
tag `v1.0.0`). To be signed by the author on 2027-01-04 at commit ⟨…⟩.

### 6.2 Run once

Held-out and new-parameter systems are refused by the code unless `SFD_FINAL=1`. Board records are listed with their
hashes in a manifest committed before scoring. Wild data is opened only after the signed tag exists.

### 6.3 Chain of custody

Everything a result depends on is pinned by hash:

| What | How |
|---|---|
| Our code, methods, truth tables | git, tagged at the freeze |
| Python environment | `requirements.lock`: all 138 packages with SHA-256, installable with `--require-hashes` |
| Simulated systems | dysts 1.0 (in the lock); truth computed by us and committed |
| External code | TISEAN, DynaMix-python and Panda at full commit hashes (`bench/tisean/build-upo.sh`, `bench/pinned.py`, `bench/ext/fetch.sh`) |
| Pretrained weights | Hugging Face revisions passed at load time; file hashes in `bench/ext/SHA256SUMS`; source checkouts checked against their pinned commits at run time (`bench/pinned.py`); forecast caches stamped with the pins and seed |
| Randomness | seeds for records, model training and DynaMix's sampled forecasts |
| Wild data | source URL, retrieval date, licence and SHA-256 per file (`data/wild/fetch.py`); redistributable files committed, because agencies revise living series |
| Board data | manifest of every post-freeze record with SHA-256; firmware hashes reproducible from source |

The circuit recordings go to a Zenodo deposit with a DOI at the release of the scored run, so every release with results can be reproduced (`data/DATASETS.md` section 5).

## 7. Expected results

Each expectation is stated so the scored run can prove it wrong. Development numbers are the share of fixed points with
every eigenvalue within 10 % on the 55 3-D development systems, at 0 / 1 % noise. DynaMix forecasts are random draws, and
Panda draws random polynomial patch indices each time the model is built: the released checkpoint does not store the
ones it was trained with, so every load is a slightly different model. Both are seeded (seed 0, before every DynaMix
forecast and before every Panda load); the seeded reruns of 2026-12-30 moved every pretrained score by at most 3 points,
inside its range, and left every row of the table below unchanged.

### 7.1 What development shows

| Method | Full state | One signal |
|---|---|---|
| LQN | 51 / 45 % | 12-13 / 3-6 % |
| SINDy | 59 / 60 % (44 % at 3 %) | 10 / 9 % |
| RKNet | 41 / 39 % (20 % at 3 %) | 17 / 9 % |
| Reservoir, free run read by SINDy | 56 / 53 % | 10 / 9 % |
| Reservoir, pieces read by LQN | ⟨check at frozen settings⟩ | 7 / 5 % |
| DynaMix: slow points / forecast / 1-turn pieces | 0 / 5 / 12 % (clean) | pieces 2 / 1 % |
| Panda: forecast / 0.4-turn pieces | 0 / 10 % (clean) | not run in development |
| Restarts, true record | 56 / 49 % | not run in development |
| So et al.; TISEAN `upo` | growth rate within 10 %: 24 / 24 %; about 10 % | `upo` is one-signal by design |

Three things stand out before any scored run: (1) one signal costs most of the accuracy, for every method; (2) on the
full state SINDy (59 / 60 %) and the reservoir's free run read by SINDy (56 / 53 %) match or beat LQN (51 / 45 %), while
RKNet scores lower (41 / 39 %), and nobody beats LQN clearly on one signal; (3) the pretrained
forecasters forecast well and carry poor stability information, from the full state and from one signal alike.

### 7.2 Expectations for the scored runs

**Simulated systems** (held out and new parameters):
- S1. LQN full state falls inside its development range: 41-62 % at 0 % noise, 34-57 % at 1 %. *P = 0.7*
- S2. At 1 % noise the order is SINDy, then reservoir (free run SINDy) and LQN together, then RKNet, then the
  pretrained models. *P = 0.5*
- S3. DynaMix and Panda score at most 20 % on every readout. *P = 0.84* (calculated)
- S4. Every method scores lower from one signal than from the full state. *P = 0.9*
- S5. At most 5 of the 24 method and noise-level scores on the new-parameter systems fall outside their held-out ranges. *P = 0.77* (calculated)
- ⟨S6, new with "all methods on all data": no method beats LQN by more than its development range from one signal.⟩

**Boards:**
- B1. On clean records, the global fits (SINDy, RKNet, reservoir) do as well on jerk as on the simulated jerk-like
  systems at matched noise. *P = 0.5*
- B2. The two boards of each design agree within their resampling ranges. *P = 0.7*
- B3. LQN finds x* within 0.2 std on every jerk setting, from the full state. *P = 0.6*

**Wild data** (`results/EXPECTED_RESULTS.md` section 3):

| Record | Predictions |
|---|---|
| Laser | L1 one saddle-focus candidate, not two (P 0.8); L2 it passes both checks (0.3); L3-L5 its type, rotation-to-decay ratio and growth per turn, conditional on L2 |
| ECG | E1 candidates near the baseline (0.8); E2 none passes both checks (0.7); E3 if one does, it is stable or a slow node (0.7) |
| ENSO | N1 nothing passes both checks (0.85); N2 if something does, its period is 2-7 years (0.6) |
| Sunspots | SN1 candidates near solar minimum (0.6); SN2 none passes both checks (0.8); SN3 if one does, an unstable focus with a 9-13 year period (0.5) |
| Central Park temperature | CP1 nothing passes (0.95); CP2 the record check flags it before any method runs (0.4) |
| Treasury yield | T1 nothing passes (0.95); T2 the record check flags it as trending (0.3) |
| Bonn EEG, sets A and E | BA1 fewer than 5 of 100 set-A segments pass (0.85); BE1 more set-E segments pass than set-A (0.6); BE2 fewer than 20 of 100 set-E segments pass (0.8); BE3 a passing set-E candidate is unstable and rotates (0.5) |

## 8. Results

8.1 Simulated systems: full state and one signal, by method, by noise. 8.2 Boards. 8.3 Wild data, record by record,
against the signed predictions. 8.4 Deviations from the protocol, if any.

## 9. Discussion

- Which method, when: full state against one signal; noise; what the families are good for.
- What one signal costs, and whether better embeddings could recover it (Broomhead & King did not).
- Pretrained forecasters: good forecasts, poor stability; what that means for using them as models of a system.
- Training-corpus overlap: DynaMix was trained on 34 systems of the dysts lineage and Panda on descendants of 129
  founder systems (`notes/pretrained-corpus.md`). Pretrained scores are reported in three columns, never blended: systems
  in a model's training corpus, the same systems at unseen parameters, and systems out of its corpus, labelled before
  the freeze in `bench/truth/pretrained_corpus.csv` ("unknown" where it cannot be verified).
- Limitations: pretrained models may have seen some benchmark systems in training (above); low dimension (mostly 3-D); hyperbolic points only; one circuit topology per design; held-out systems
  seen by early sweeps (the new-parameter set is the cleaner test); the one-signal embedding assumed one-to-one near each
  fixed point; few public "should work" wild records.
- Next: pretraining aimed at fixed points (`notes/later/next-paper.md`).

## Use of AI

⟨Check the journal's current policy.⟩

The author used Claude (Anthropic) throughout: it proposed changes to the 1993 method, wrote code, ran the benchmarks
and drafted text. The author set the question, scope and thesis, chose and froze the methods, built the circuits, and
reviewed the results. The author takes responsibility for the content.

## Data and code availability

Code, truth tables, frozen settings and the hashed environment: ⟨repository⟩, tag `v1.0.0` (later patch releases fix bugs only). Circuit designs, firmware and
capture software: chaotic-jerk-circuit and chaotic-lorenz-circuit repositories (CERN-OHL-S-2.0, MIT). Board recordings
and wild data: ⟨Zenodo DOI⟩, with the custody record of §6.3.

## References

⟨New entries marked +; check every entry.⟩

- Andrzejak, R. G. et al. (2001). Indications of nonlinear deterministic and finite-dimensional structures in time series of brain electrical activity. *Phys. Rev. E* 64, 061907. +
- Barter, E. et al. (2021). A closed form for Jacobian reconstruction from time series. *Proc. R. Soc. A.*
- Boers, N. (2021). Observation-based early-warning signals for a collapse of the AMOC. *Nat. Clim. Change.*
- Broomhead, D. S. & King, G. P. (1986). Extracting qualitative dynamics from experimental data. *Physica D* 20, 217. +
- Brown, R., Bryant, P. & Abarbanel, H. D. I. (1991). Computing the Lyapunov spectrum of a dynamical system from an observed time series. *Phys. Rev. A* 43, 2787. + ⟨verify⟩
- Brunton, S. L., Proctor, J. L. & Kutz, J. N. (2016). Discovering governing equations from data by sparse identification of nonlinear dynamical systems. *PNAS* 113, 3932. +
- Deyle, E. R. et al. (2016). Tracking and forecasting ecosystem interactions in real time. *Proc. R. Soc. B.*
- Farber, R., Lapedes, A., Rico-Martinez, R. & Kevrekidis, I. G. (1993). Identification of continuous-time dynamical systems: neural network based algorithms and parallel implementation. arXiv:comp-gas/9305001.
- Gilpin, W. (2021). Chaos as an interpretable benchmark for forecasting and data-driven modelling. *NeurIPS Datasets and Benchmarks.*
- Goldberger, A. L. et al. (2000). PhysioBank, PhysioToolkit, and PhysioNet. *Circulation* 101, e215. +
- Hakim, G. & Masanam, S. (2024). Dynamical tests of a deep-learning weather prediction model. arXiv:2309.10867.
- Hegger, R., Kantz, H. & Schreiber, T. (1999). Practical implementation of nonlinear time series methods: the TISEAN package. *Chaos* 9, 413. +
- Kaptanoglu, A. A. et al. (2023). Benchmarking sparse system identification with low-dimensional chaos. *Nonlinear Dyn.*
- Kawatsu, K. (2024). Local-manifold-distance-based regression. *R. Soc. Open Sci.* 11, 231795.
- Kobayashi, M. U., Nakai, K., Saiki, Y. & Tsutsumi, N. (2021). Dynamical system analysis of a data-driven model constructed by reservoir computing. *Phys. Rev. E* 104, 044215.
- Kube, M. C. (1993). *Neural Network Modeling of Copper Electrodissolution.* PhD dissertation, University of Virginia.
- Lai, J., Bao, A. & Gilpin, W. (2026). Panda: a pretrained forecast model for chaotic dynamics. *ICLR.* + ⟨verify title⟩
- Lathrop, D. P. & Kostelich, E. J. (1989). Characterization of an experimental strange attractor by periodic orbits. *Phys. Rev. A* 40, 4028.
- Menne, M. J. et al. (2012). An overview of the Global Historical Climatology Network-Daily database. *J. Atmos. Oceanic Technol.* 29, 897. +
- Park, J., Yang, N. T. & Chandramoorthy, N. (2024). When are dynamical systems learned from time series data statistically accurate? *NeurIPS.*
- Rico-Martinez, R., Krischer, K., Kevrekidis, I. G., Kube, M. C. & Hudson, J. L. (1992). Discrete- vs. continuous-time nonlinear signal processing of Cu electrodissolution data. *Chem. Eng. Comm.* 118, 25.
- Sauer, T., Yorke, J. A. & Casdagli, M. (1991). Embedology. *J. Stat. Phys.* 65, 579. +
- Sedler, A. R., Versteeg, C. & Pandarinath, C. (2023). Expressive architectures enhance interpretability of dynamics-based neural population models. arXiv:2212.03771.
- SILSO World Data Center. Sunspot number, version 2.0. Royal Observatory of Belgium. +
- So, P. et al. (1996). Detecting unstable periodic orbits in chaotic experimental data. *Phys. Rev. Lett.* 76, 4705.
- So, P. et al. (1997). Extracting unstable periodic orbits from chaotic time series data. *Phys. Rev. E* 55, 5398.
- Sussillo, D. & Barak, O. (2013). Opening the black box. *Neural Comput.*
- Takens, F. (1981). Detecting strange attractors in turbulence. *Lecture Notes in Mathematics* 898, 366. +
- Tian, X., Holdaway, D. & Kleist, D. (2026). Evaluating machine learning weather models for data assimilation. *Geophys. Res. Lett.* 53(2).
- Versteeg, C. et al. (2026). Computation-through-Dynamics Toolkit. *PLoS Comput. Biol.* 22(10), e1014755.
- Weigend, A. S. & Gershenfeld, N. A. (eds.) (1994). *Time Series Prediction: Forecasting the Future and Understanding the Past.* Addison-Wesley. +
- Weinans, E. et al. (2021). Evaluating the performance of multivariate indicators of resilience loss. *Sci. Rep.* 11, 9148.
- Williamson, M. S. & Lenton, T. M. (2015). Detection of bifurcations in noisy coupled systems from multiple time series. *Chaos.*
- ⟨DynaMix: Hemmer, Durstewitz et al., 2025, verify; Hübner, Abraham & Weiss 1989; Haken 1975; Jin 1997⟩
