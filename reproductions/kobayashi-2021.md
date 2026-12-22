# Reproduction: Kobayashi et al. (2021), Lorenz

> M. U. Kobayashi, K. Nakai, Y. Saiki and N. Tsutsumi, "Dynamical system analysis of a data-driven model constructed by reservoir computing," *Phys. Rev. E* **104**, 044215 (2021). [arXiv:2102.13475](https://arxiv.org/abs/2102.13475)

**Claim tested:** a reservoir-computing model trained on Lorenz data recovers the system's unstable fixed points and eigenvalues more precisely than estimates made directly from the training data.

**Result:** the claim holds with 1 % measurement noise and reverses without noise. The paper does not include the direct-from-data comparison; this reproduction adds it.

## Setup

Lorenz system (σ = 10, r = 28, b = 8/3). Settings stated in the paper are used as given: 2000 reservoir nodes, time step 0.01, spectral radius 0.99, leak rate 0.3, ridge parameter 0.002, input of all three variables plus one copy delayed by 0.11, training length 5000 time units (500,000 samples). As in the paper, eigenvalues come from a cubic regression fitted to the model's own free run.

Not stated in the paper, chosen here: a sparse reservoir matrix (20 nonzeros per row), uniform input weights on standardized inputs, and an input scale picked by held-out forecast time, never by the true answer. Details are in the header of [`bench/kobayashi.py`](../bench/kobayashi.py).

## Results

![Error in the real eigenvalue at C+ and C- by route, without noise and with 1 % noise](kobayashi-2021-errors.png)

*Each dot is one fixed point (C+ or C-) of one network or one noise draw. Hollow red: the reservoir's free run left the attractor.*

Error in the real eigenvalue at the two off-origin fixed points, the hardest quantity to recover:

| Route | No noise | 1 % noise |
|---|---|---|
| Reservoir, then cubic fit to its free run (the paper's route) | 1-3 % for 1 of 3 networks; the other 2 free runs left the attractor | **0.03-0.2 %** (3 of 3 networks) |
| Same cubic fit directly on the data | **0.003 %** | 16-17 % |
| Cubic fit on smoothed data (4 windows) | — | 1.5-9 %; best window 1.5-2 % |
| Local quadratic fit directly on the data | 0.05-0.08 % | 47 %; one point missed |

## Findings

1. **With noise, the claim holds.** The trained reservoir acts as a denoiser: its free run gives at least 7 times smaller error than the best smoothed direct fit, and that smoothing window could only be chosen by knowing the answer.
2. **Without noise, the claim reverses.** Direct fits are nearly exact, and the reservoir only adds error. Two of three free runs left the attractor despite good short-term forecasts; adding a little training noise, as the paper does for Rössler, stabilized all three.
3. **The model's own fixed points are accurate** even when its free run fails, within 0.06 % for the complex pair in all six networks. Its fixed point at the origin is partly an artefact: with no bias term, the zero state is always a fixed point.

## Limits

One system, which is exactly quadratic and so favours every polynomial fit, the paper's included. One noise realization; very long training data. Smoothed-data controls were started at the true fixed points, so they test accuracy, not detection.

## Run it

```
python bench/kobayashi.py [--quick]     # reproduction -> results/kobayashi-lorenz.{json,log}
python bench/kobayashi_controls.py      # direct controls -> results/kobayashi-controls.txt
python bench/kobayashi_figure.py        # the figure above, from those results
```
