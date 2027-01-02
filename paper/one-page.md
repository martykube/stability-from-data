# One page (drafting aid)

> **ILLUSTRATIVE RESULTS.** Every result in this file is invented, marked ⟨…⟩, to test the story's shape before the
> scored runs exist (Marty, 2026-12-30). None of it is a result; no scored run exists yet. Replace with the scored numbers, or cut the claim, before
> this text goes anywhere.

**Unstable fixed points from one measured signal: a ground-truth benchmark from simulation, through open circuits, to
wild data**

*The question.* Unstable fixed points and their eigenvalues organise chaotic dynamics, and their eigenvalues survive any
smooth change of coordinates, so in principle one measured signal carries them. In practice nobody knows how well they
can be recovered, because methods are rarely scored against a known answer.

*What we did.* We rebuilt a local fixed-point method from the 1990s (fit the dynamics near a trial point, solve for the
zero, repeat) as LQN, adding curvature, automatic neighbourhood sizes and calibrated error bars. We compared it with 12
methods a reviewer would ask about, in four families: local fits (straight-line baseline, So et al., TISEAN), fitted
global models (SINDy, an integrator-trained network), reservoir computing, and two pretrained forecasting models
(DynaMix, Panda). All were tuned on 59 development systems only, then frozen and signed, and run once on three kinds
of data with less truth at each step:
1. **Simulation:** held-out flows and 90 flows at new parameter values, exact truth.
2. **Open circuits:** a jerk circuit and a Lorenz circuit, two boards each, keyed from each board's own data; the
   circuit algebra predicts the key, and the boards agree to about 1 %.
3. **Wild records:** a laser, an ECG, EEG, sunspots, ENSO, daily weather and bond yields, from "should work" to "no
   way", with predictions signed before the data were opened. The test there is whether a method answers only when
   the record supports it.

Every method runs from the full state where it exists, the best it can do, and from one signal through a frozen delay
embedding, what an experiment provides. Every expected result was written down before the run with a stated
probability, so the predictions themselves are scored too.

*What we found* ⟨illustrative⟩.
- **The full state is not the problem.** The best methods recover every eigenvalue within 10 % for about half the
  held-out fixed points ⟨SINDy 55 %, LQN 48 %, reservoir 50 %; pretrained models at most 13 %⟩.
- **One signal costs most of it,** for every method ⟨LQN 11 %, best 15 %, and no method beats LQN there by more than
  its uncertainty⟩. A smoothed embedding (Broomhead & King) did not help.
- **Forecasting is not stability.** The pretrained models forecast well and carry little stability information, from
  the full state ⟨≤ 12 %⟩ and from one signal ⟨1 %⟩.
- **The circuits behave like the simulations.** ⟨LQN finds the jerk fixed point on all eight settings and its eigenvalues
  within 3 % of each board's key from the full state, within 10 % on 2 of 8 settings from one signal⟩.
- **On wild data the method knows when to say "not found".** A candidate counts only if it beats surrogate records and
  the record's two halves agree; on development systems these checks keep a minority of real fixed points and almost
  no false ones, so a miss was the likely outcome even for the laser (we gave a pass 30 %). ⟨Illustrative: no no-way
  record produced anything that passed; the ECG's slow points were rejected as not fixed points; the laser gave the
  predicted single saddle-focus candidate, which failed the split-record check; 16 of 21 signed wild-data predictions held.⟩

- **Our own predictions were about as right as we said.** Every expected result carried a probability, three of them
  calculated from the development systems; scored as a set, they test our judgment the way the benchmark tests the
  methods ⟨illustrative: of the claims given about 0.8, 8 of 10 held⟩.

*Why it matters.* For anyone estimating stability from data, this says what to expect, which tool to use, and that a
good forecast is no evidence of correct stability. A method that declines when the record is thin is worth more than one
that always answers.

*How.* Public repository from day one, development history included; settings frozen before the scored runs; every
package, weight file and data file pinned by hash; AI-assisted throughout (Claude, Anthropic), with the author's
decisions on the record.
