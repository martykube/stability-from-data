# So et al. and Kobayashi et al.: what the papers say vs what we did (2026-12-16)

## So et al. 1996 (PRL 76, 4705) and 1997 (PRE 55, 5398)

Core transform and S from successive differences: our code matches PRL Eq. 4 and PRE Eqs. 3-4. Differences:

| Item | Papers | Ours | Action before the Jan 4 freeze |
|---|---|---|---|
| S (local Jacobian) | PRL: d + 1 successive differences. PRE II E: least squares over M >= d neighbours, in space or time | Successive differences only | Add the least-squares version; it should cope better with noise |
| Delay structure | PRE II E: only one row of the Jacobian is unknown in delay coordinates | Full matrix | Use the known structure for single-signal runs |
| Randomization size | PRL: kappa 5 to 15; PRE: R chosen so its term is comparable to the Jacobian | kappa 1, scaled by std | Tune on development systems |
| Number of random matrices | 32 to 10,000 | 50 | Test convergence |
| Stability | Average S (kappa 0) over points whose transform lands in the peak | Median S over points that START near the peak | Settled: theirs is better (results-so-ikeda-2026-12-16.md) |
| Significance | Peak height against about 20 surrogates | None | Add: same surrogates as wild-type check 1 |
| Second order | PRE II G: quadratic version, 1-D map example | None | Cite as a precursor of LQN. Implementing it is optional |

The papers treat maps. Using the transform on a flow, with a chosen time step, is our extension and must be described as such.

## Kobayashi et al. 2021 (PRE 104, 044215; arXiv:2102.13475v3)

- Eigenvalues come from a global cubic regression on the reservoir's free run (p. 4), as in our reproduction.
- Tables II and IV compare reservoir and true system. No direct-from-data fixed-point estimate is shown, so our direct controls fill a gap.
- They add small training noise for Rossler, which fits our finding that training noise stabilises the free run.
- Input: all three variables plus one delayed copy of each.
