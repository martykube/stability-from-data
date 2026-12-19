# Kevrekidis group: unstable steady states from data and from time-steppers (2026-12-19)

Lead from Ramiro Rico-Martinez (email 2026-12-18): look at the Kevrekidis group's
equation-free work for unstable fixed points. All items below are open access (arXiv);
none needed a library login. Abstract-level reading so far; full read pending.

## Closest to our problem: fixed points from a time series

- Rico-Martinez, Krischer, Kevrekidis, Kube, Hudson (1992), "Discrete- vs. continuous-time
  nonlinear signal processing of Cu electrodissolution data", Chem. Eng. Comm. 118 --
  NOT yet in our notes (citation from memory: check before use); the copper data itself is gone (Ramiro, 2026-12-18; search abandoned).
- Farber, Lapedes, Rico-Martinez, Kevrekidis (1993), "Identification of continuous-time
  dynamical systems: neural network based algorithms and parallel implementation",
  arXiv:comp-gas/9305001. Train a network inside an integrator (explicit or implicit) so the
  model is an ODE vector field, not a delay map; then do bifurcation analysis on it.
  Test: van der Pol-type oscillator trained on the limit cycle; the model recovers the
  unstable steady state at the origin with both eigenvalues positive.
  -> Directly comparable with our 1993 method and LQN. Candidate published method for the
  benchmark ("neural ODE, integrator-embedded"); also note: our not-our-case check labels a
  pure limit cycle "periodic", so their test case is out of our scope by design. Worth
  saying so in the paper, or adding a --force run on it as a cross-check.
- Rico-Martinez, Adomaitis, Kevrekidis (2000), noninvertibility of discrete-time network
  maps fitted to time series: backward trajectories can branch, so a delay-map model can
  be qualitatively wrong even when one-step error is small. Relevant to every map-based
  estimator in the bench (local linear/quadratic maps, our 1993 net).

## Equation-free: fixed points of a simulator you can only run forward

- Kelley, Kevrekidis, Qiao (2004), "Newton-Krylov solvers for time-steppers",
  arXiv:math/0404374. Newton-GMRES on F(u) = Phi_T(u) - u wrapped around a black-box
  time-stepper; finds unstable fixed points; choice of horizon T is delicate when unstable.
- Siettos, Pantelides, Kevrekidis (2003), time-stepper toolkit, arXiv:math/0302040.
- Siettos, Maroudas, Kevrekidis (2004), coarse bifurcation diagrams via feedback control,
  arXiv:nlin.AO/0302005.
- Tsoumanis, Siettos (2010), "Detection of coarse-grained unstable states of
  microscopic/stochastic systems: a timestepper-based iterative protocol", arXiv:1010.5119.

How it relates: equation-free assumes you can restart the system from a chosen state
(a simulator, or an experiment with control). We assume a single passive recording.
So these are the "if you could poke the system" baseline -- a good contrast paragraph in
the related-work section, and a possible extension (the jerk/Lorenz boards CAN be poked:
the Newton-Krylov wrapper around the real circuit is a walk-stage experiment idea).

## Next
- Read Farber et al. 1993 in full; decide whether it goes in the benchmark as a method.
- One paragraph for related work: passive data (us, So, LQN, Farber) vs. restartable
  (equation-free).
