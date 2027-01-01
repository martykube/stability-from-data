# Hardware kit: polish and next boards (2026-12-25)

Goal (Marty): each board is a product, open source and reproducible, and presented that way.

## Polish for every board (jerk, Lorenz, Rössler)
- [ ] **Explainer notebook per board:** what the circuit computes, from the equation to the schematic block by block, its fixed points and eigenvalues (MATH.md made runnable), simulation against the equations, and once boards are up, a real recording against the truth.
- [ ] **3D renders:** front, back and angled views of the assembled board, via `kicad-cli pcb render` (KiCad 9). These go at the top of each README, next to the badge. KiCad isn't on x1prime (Ubuntu's package is 7.0; the projects are KiCad 9). Render on the beelink, or install KiCad 9 from the KiCad PPA here (system change, ask first).
- [ ] **Photos and video** of the real boards drawing their attractors (`live.py` has a full-screen filming view).
- [ ] README tidy once rev 2 reaches full assembly (honest "today vs next revision" wording until then).

## Next boards
1. **Rössler with known dynamical noise:** step 1 done (`~/chaotic-rossler-circuit`, local repo). Waits for lessons from jerk rev 1.
2. **Lorenz-96 "weather board": queued (Marty, 2026-12-25). Not needed for paper 1.** Part of the simulation board farm.
   - Model: N variables on a circle of latitude, x_i' = (x_{i+1} − x_{i−2}) x_{i−1} − x_i + F; F = 8 is the standard chaotic setting. Lorenz's 1996 toy atmosphere, and the standard test bed for weather data assimilation and ML weather emulators.
   - **Why it fits analog hardware so well:** the AD633 computes W = (X1 − X2)(Y1 − Y2)/10 + Z. Its differential inputs give the advection term (x_{i+1} − x_{i−2}) · x_{i−1} directly, and its Z input can add −x_i + F. That makes each cell one AD633 plus one integrator: a ring of identical cells, modular and tileable (5, 6 or 8 cells).
   - **Exact truth in closed form:** the fixed point is x_i = F for all i. The Jacobian is circulant, so its eigenvalues are λ_k = −1 + F(ω^k − ω^{−2k}), ω = e^{2πi/N}, k = 0…N−1 (checked numerically to 1e−14). At F = 8: N = 5 has 2 unstable directions (7.94 ± 12.31i); N = 8 has 4 (7 ± 8i, 4.66 ± 13.66i). That makes it a high-dimensional test, with several unstable directions at once, and the answer is still exact.
   - Calibration: per-cell freeze-and-release, as on the Lorenz board. Noise block: the shared design from REV2.md.
   - First steps: check the literature for analog Lorenz-96 builds; then an idealised SPICE check like `rossler_core.py`.

## The simulation board farm
Jerk (piecewise-linear, 3-D), Lorenz (quadratic, 3-D, self-calibrating), Rössler (spiral chaos, known dynamical noise), Lorenz-96 (N-D ring, several unstable directions). Each is open, reproducible, has an exact or measured truth, and shares one Pico 2 firmware and protocol, the noise block and the JLC flow. A rack of these (the 3D-printed-rack side project) is the data source for paper 2.

## Order of work (Marty, 2026-12-25)
1. Bring up jerk and Lorenz rev 1 (from Sunday 2026-12-27); fill in the REV2.md lessons tables.
2. Rev 2 of both (noise path, full assembly), alongside the new boards.
3. Rössler, then Lorenz-96. Marty will order a few of each as soon as a design is ready.
