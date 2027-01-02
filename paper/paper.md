# Unstable fixed points from one measured signal: a benchmark

Marty Kube, Beaver Creek Consulting, Reston, Virginia, USA ⟨co-authors to confirm⟩

*Release candidate (`v1.0.0-rc1`): the freeze and the scored run are pending; until `v1.0.0`, conclusions are from development and the stated predictions.*

How well can an unstable fixed point and its eigenvalues be recovered from one measured signal? The question comes up
wherever a system is modelled from its data, from chemistry to climate and AI weather models, yet the methods are
rarely scored against a known answer. We survey them, local fits, global model fits and pretrained forecasters, on
simulated systems with exact answers, circuit boards with answers measured on each board, and real recordings where
nobody knows the answer. The methods were tuned on development systems, then run once across all the data, and we
report what they found. ⟨Results: with the full state, global and local fits each
recover about half the fixed points; from one signal, far fewer; pretrained forecasters, almost none, so a good
forecast is no evidence of correct stability.⟩ Code, data and hardware are public.

## 1. Introduction

Somewhere in an irregular record the trajectory slows, settles, and spirals back out with growing swings: it is passing
an unstable fixed point, and the speed and turning rate of that spiral are the point's eigenvalues. They are a strict
test of any model of the system, and the same question is asked in climate [Boers 2021], ecology [Deyle et al. 2016],
learned models of neural and physical systems [Sussillo & Barak 2013; Kobayashi et al. 2021] and AI weather models
[Hakim & Masanam 2024]. Here we survey a range of methods across a range of data to see how close the state of the art comes.

Choosing a method for such a record is hard. The literature offers many, each shown on data of its own: often a
single experimental system, where the true answer cannot be known, with no other method run on the same data and
rarely the code and data to rerun it. An estimate from chaotic copper-dissolution data, the starting point of this
work [Kube 1993], is one example. Existing benchmarks do not close the gap: they score
forecasts or fitted coefficients, not fixed-point stability [Gilpin 2021; Kaptanoglu et al. 2023] (S2).

This benchmark puts a wide range of methods through the same test, a series of data sets with less ground truth at each step. Simulated flows give exact answers. Two chaotic
circuits give real noise and drift with an answer key measured on each board. Real recordings give no answer, and
there the test is honesty: a method should answer where the record supports it and decline everywhere else. A claim on
real data is trusted only if the same frozen method passed the first two steps. The methods are tuned on a development set of
simulated systems only, and then applied to the evaluation data sets: held-out simulated
systems, the boards and the wild recordings. The held-out split protects every choice made after 2026-12-15; LQN's
quadratic form was chosen earlier, with all 90 systems in view, and the same 90 systems at new parameters test that
choice on unseen trajectories of the same equations.

The main conclusions, from development:
- **One signal is hard:** it costs most of the accuracy, for every method.
- **The full state is not the problem:** the best global model fits match or beat the local fits, each recovering
  about half the fixed points.
- **Forecasting is not stability:** pretrained forecasters forecast these systems well and recover almost none of the
  fixed points.

## 2. Methods surveyed

From the literature we selected methods that estimate a fixed point and its eigenvalues from a recording alone, across
four families, each reproduced from its paper or run from released code (Table 1; settings in S3).

**Table 1.** The four families.

| Family | Idea | Methods |
|---|---|---|
| Local fits | fit the dynamics only near a candidate point | straight-line fit; LQN; So et al. [1996, 1997]; TISEAN `upo` [Hegger et al. 1999] |
| Fitted global models | fit the whole record, then linearise the model | SINDy [Brunton et al. 2016]; an integrator-embedded network, RKNet [Farber et al. 1993] |
| Reservoir computing | learn a surrogate, then read it | Kobayashi et al. [2021] reservoir, read by LQN or SINDy |
| Pretrained forecasters | given the record as context, never trained on it | DynaMix; Panda [Lai et al. 2026]; read by LQN on the data they generate |

**Reading an answer.** Local fits return a fixed point and its eigenvalues directly: LQN, for example, fits the
velocity near a trial point with a quadratic and steps to where the fit is zero (S4). Global models and the reservoir
are read by Newton's method on the fitted model. Pretrained forecasters have no equations to solve, so LQN reads the
data they generate: a long forecast, short forecasts from the true history, and restarts near candidate points.

**Full state and one signal.** In principle one signal, delay-embedded, gives the eigenvalues as well as the full
state does [Takens 1981; Sauer et al. 1991], so every method runs on both where it can, and the gap between them is
the price of a single measurement.

**Shared rules.** One signal is the first coordinate in a delay embedding of dimension 3 with a lag of a quarter of the
first autocorrelation minimum, frozen from a development sweep. A candidate is **found** within 0.2 attractor standard
deviations of a true fixed point and **accurate** if every eigenvalue is within 10 %; the headline is the share of
true fixed points found and accurate, with false points reported beside it and 90 % ranges from resampling whole
systems. A crash or a model that blows up scores as nothing found, never retried.

## 3. Data and ground truth

The data go from simulated systems, through circuit boards, to real recordings. The answers can be calculated for
the simulated systems and measured for the boards; for the real recordings they are not known.

**Simulated systems.** 90 published chaotic flows from the dysts collection [Gilpin 2021], 144 saddle and saddle-focus
fixed points, truth by root-finding and Newton refinement on the equations. They are split before any tuning: 59
development systems for tuning, 31 held out, and the same 90 at parameters moved by up to 10 % as a second unseen set.

**Circuit boards.** A jerk circuit and a Lorenz circuit, two boards each, open hardware. The answer key is each board's
own equations, fitted to its recordings, not the schematic: parts tolerances and converter offsets cancel. It can be
checked, because the circuit algebra predicts the eigenvalues from the parts (Fig. 1). The keys agree with the algebra
to about 1 %, except one board's growth rate, 3-4 % low, which we report; repeated keys agree within 0.1 % (jerk) and
0.3 % (Lorenz). Scored recordings are taken after the freeze.

**Figure 1.** ⟨State diagrams of the two boards with their fitted fixed points (`data/hardware/state-diagrams.png`),
and design against measured eigenvalues.⟩

**Real recordings.** Seven public records, from easy to hard (Table 2). Where the record suggests a low-dimensional
system, a method should find a candidate and bound it; the checks on real data are strict enough that even there a
miss is the likelier outcome. Everywhere else we expect, and want to see, a negative answer: a method that declines
rather than invents a fixed point. The expected results for each record were signed before it was opened (S7).

**Table 2.** The real recordings, from easy to hard.

| Record | Description | Source | Expected |
|---|---|---|---|
| Santa Fe laser | far-infrared NH3 laser intensity | Weigend & Gershenfeld 1994 | the best case: one saddle-focus candidate; passing both checks less likely than not |
| ECG | human heart, normal sinus rhythm | Goldberger et al. 2000 | candidates at the quiet baseline between beats; none passes |
| Sunspots | monthly mean sunspot number | SILSO | at the edge: candidates near solar minimum; none passes |
| Bonn EEG | healthy (set A) and seizure (set E) segments | Andrzejak et al. 2001 | at the edge: more seizure than healthy segments pass, still fewer than 20 of 100 |
| ENSO | monthly Niño 3.4 sea-surface temperature | NOAA Climate Prediction Center | none passes |
| Central Park temperature | daily maximum | Menne et al. 2012 | control: none passes |
| 10-year Treasury yield | daily | Federal Reserve, via FRED | control: none passes |

On real data a candidate must also pass two checks, against surrogate records and between the record's two halves
(S5).

## 4. Protocol

The methods were tuned on the development systems only, then frozen with the data, scoring and expected results in a
signed tag (`v1.0.0`, 2027-01-04), and run once on everything else. Anything changed afterwards is a reported
deviation. Each expected result carries a stated probability: most are judgments from development, three are
calculated by resampling the development systems; after the run they are scored as a set, a test of our own
calibration beside the test of the methods. Every input, from packages and pretrained weights to downloaded records, is
pinned by hash, so the scored run can be repeated byte for byte (S6).

## 5. Results

⟨Scored results replace this section: Table 3 (share found and accurate, by method, full state and one signal, held-out
and new-parameter systems), Figure 2 (the same by family and noise), boards, and the seven records claim by claim.
Until then, what development shows and what was predicted:⟩

**Development (59 systems, 0 / 1 % noise).** With the full state, SINDy (59 / 60 %) and the reservoir's free run read by
SINDy (56 / 53 %) match or beat LQN (51 / 45 %); RKNet is lower (41 / 39 %). From one signal
every method drops to 17 % or less (LQN 12 / 3 %). Pretrained forecasters score 0-13 % however they are read, though
they forecast well.

**Predicted.** LQN's held-out score falls inside its development range (P 0.7); every method scores lower from one
signal (0.9); pretrained readouts stay at or below 20 % (0.84). On the boards, the global fits do as well as on similar
simulated systems (0.5). On real data we expect misses: the laser candidate passes both checks with P 0.3, and nothing
passes on the temperature and bond records (0.95). The 29 claims and their probabilities are in S7.

## 6. Discussion

Development supports the conclusions stated at the outset; the scored run tests them.

**One signal is hard.** Every method loses most of its accuracy when it sees one signal instead of the full state. The
loss is in the embedding, not the fit: the same methods do well from the full state. Better embeddings, not better
local or global fits, are where the next gain lies; a smoothed embedding [Broomhead & King 1986] did not provide it.

**The full state is not the problem.** With every variable measured, the best methods recover about half the fixed
points with every eigenvalue within 10 %, and the best global fits match or beat the local fits built for the job. The
growth rate, small beside the rotation, is what most often fails.

**Forecasting is not stability.** Pretrained forecasters reproduce the motion of these systems and miss their
fixed-point structure, however they are read, consistent with Park et al. [2024]. A good forecast is no evidence that
a model's stability is right.

**Declining is an answer.** On records that cannot support a fixed point, a method that reports nothing is right, and
one that reports a confident point is wrong. The checks on real data are built to make declining the default.

Limitations: mostly 3-D systems, hyperbolic fixed points only, one circuit design per type, pretrained models that
may have seen some benchmark systems in training (reported separately, S8), held-out systems seen by LQN's earliest
sweeps (the new-parameter set is the cleaner test), and a one-signal embedding assumed, not verified, to be one-to-one
near each fixed point.

## Data and code availability

Everything needed to check or extend this work is public:
- **The repository** ⟨github.com/martykube/stability-from-data⟩, public since the first day: code, truth tables,
  every development result and every decision with its date, and the frozen protocol at tag `v1.0.0`. Continuous
  integration reruns the checks on every change.
- **The environment:** every package, pretrained weight file and downloaded record pinned by hash, so the scored run
  repeats byte for byte.
- **The hardware:** circuit designs, firmware and capture software in chaotic-jerk-circuit and chaotic-lorenz-circuit
  (CERN-OHL-S-2.0, MIT), so anyone can build a board and record their own data.
- **The board recordings:** ⟨Zenodo DOI⟩, with their chain of custody.

## Use of AI

The author used Claude (Anthropic) throughout: it wrote most of the code, ran the benchmarks and drafted text. The
author set the question and scope, chose and froze the methods, built the circuits and reviewed the results, and takes
responsibility for the content.

## References

- Andrzejak, R. G. et al. (2001). Indications of nonlinear deterministic and finite-dimensional structures in time series of brain electrical activity. *Phys. Rev. E* 64, 061907.
- Boers, N. (2021). Observation-based early-warning signals for a collapse of the AMOC. *Nat. Clim. Change.*
- Broomhead, D. S. & King, G. P. (1986). Extracting qualitative dynamics from experimental data. *Physica D* 20, 217.
- Brunton, S. L., Proctor, J. L. & Kutz, J. N. (2016). Discovering governing equations from data by sparse identification of nonlinear dynamical systems. *PNAS* 113, 3932.
- Deyle, E. R. et al. (2016). Tracking and forecasting ecosystem interactions in real time. *Proc. R. Soc. B.*
- Farber, R., Lapedes, A., Rico-Martinez, R. & Kevrekidis, I. G. (1993). Identification of continuous-time dynamical systems: neural network based algorithms and parallel implementation. arXiv:comp-gas/9305001.
- Gilpin, W. (2021). Chaos as an interpretable benchmark for forecasting and data-driven modelling. *NeurIPS Datasets and Benchmarks.*
- Goldberger, A. L. et al. (2000). PhysioBank, PhysioToolkit, and PhysioNet. *Circulation* 101, e215.
- Hakim, G. & Masanam, S. (2024). Dynamical tests of a deep-learning weather prediction model. arXiv:2309.10867.
- Hegger, R., Kantz, H. & Schreiber, T. (1999). Practical implementation of nonlinear time series methods: the TISEAN package. *Chaos* 9, 413.
- Kaptanoglu, A. A. et al. (2023). Benchmarking sparse system identification with low-dimensional chaos. *Nonlinear Dyn.*
- Kobayashi, M. U., Nakai, K., Saiki, Y. & Tsutsumi, N. (2021). Dynamical system analysis of a data-driven model constructed by reservoir computing. *Phys. Rev. E* 104, 044215.
- Kube, M. C. (1993). *Neural Network Modeling of Copper Electrodissolution.* PhD dissertation, University of Virginia.
- Lai, J., Bao, A. & Gilpin, W. (2026). Panda: a pretrained forecast model for chaotic dynamics. *ICLR.* ⟨verify title⟩
- Menne, M. J. et al. (2012). An overview of the Global Historical Climatology Network-Daily database. *J. Atmos. Oceanic Technol.* 29, 897.
- Park, J., Yang, N. T. & Chandramoorthy, N. (2024). When are dynamical systems learned from time series data statistically accurate? *NeurIPS.*
- Sauer, T., Yorke, J. A. & Casdagli, M. (1991). Embedology. *J. Stat. Phys.* 65, 579.
- SILSO World Data Center. Sunspot number, version 2.0. Royal Observatory of Belgium.
- So, P. et al. (1996). Detecting unstable periodic orbits in chaotic experimental data. *Phys. Rev. Lett.* 76, 4705.
- So, P. et al. (1997). Extracting unstable periodic orbits from chaotic time series data. *Phys. Rev. E* 55, 5398.
- Sussillo, D. & Barak, O. (2013). Opening the black box. *Neural Comput.*
- Takens, F. (1981). Detecting strange attractors in turbulence. *Lecture Notes in Mathematics* 898, 366.
- Weigend, A. S. & Gershenfeld, N. A. (eds.) (1994). *Time Series Prediction: Forecasting the Future and Understanding the Past.* Addison-Wesley.
- ⟨DynaMix: Hemmer, Durstewitz et al., NeurIPS 2025, verify.⟩
