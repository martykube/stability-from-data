# Kobayashi et al. 2021 on Lorenz (r = 28): reproduction plus direct controls, 2026-12-15

`bench/kobayashi.py`, `bench/kobayashi_controls.py`; outputs `results/kobayashi-lorenz.{json,log}`, `results/kobayashi-controls.txt`.
Paper settings where stated (N 2000, dt 0.01, T 5000 = 500,000 samples). Input scaling, matrix distributions and density are NOT stated; ours are in the script header. Input scaling was picked by held-out forecast time, not by the truth.

## Error of the REAL eigenvalue at C+/C- (the hard one)

| Route | Noise 0 | Noise 1 % |
|---|---|---|
| Reservoir, then cubic fit to its free run (their route) | 1-3 % for 1 of 3 networks; the other 2 free runs failed | **0.03-0.2 % (3 of 3 networks)** |
| Same cubic fit directly on the data | 0.003 % | 16-17 % |
| Cubic fit on smoothed data (4 windows, 3 noise draws) | - | 1.5-9 % (largest error over the 3 eigenvalues) |
| LQN directly on the data | 0.05-0.08 % | 47 % at C+; C- missed |
| LQN on smoothed data, k 1000-4000 | - | 34-76 % (largest error over the 3 eigenvalues) |

## Reading

1. **Their claim holds here under noise.** The reservoir acts as a denoiser: its clean free run gives at least about 7x smaller error than the best smoothed cubic, whose window we could only pick by knowing the truth.
2. **Without noise the claim reverses.** Direct fits are near exact and the reservoir only adds error. Two of three free runs left the attractor (std ratio 0.12; z std 2.6x), despite good forecasts. Training noise stabilised all three.
3. **The model's own fixed points are accurate even when its free run fails**: C+/C- within 0.0011 std and complex pair within 0.06 % in all 6 networks. Its unstable eigenvalue at the origin is 3-7 % off. Its exact location at O is an artefact: with no bias term, r = 0 is always a fixed point. Each model also has 1-4 extra fixed points.
4. **LQN is not competitive on noisy, finely sampled Lorenz.**

## Limits

One system; one noise draw and one trajectory for the reservoir; very long data (500,000 samples). Lorenz is exactly quadratic, which favours every polynomial step, including theirs. Smoothed controls were started at the true points, so they test accuracy, not detection.
Next: non-polynomial systems, benchmark-length data (300 periods), more noise draws; then test "denoise with a model, then LQN".
