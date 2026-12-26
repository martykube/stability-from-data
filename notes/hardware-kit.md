# Hardware kit: polish and next boards (2026-12-25)

Goal (Marty): each board is a product, open source and reproducible, and presented that way.

## Polish for every board (jerk, Lorenz, Rössler)
- [ ] **Explainer notebook per board:** what the circuit computes, from the equation to the schematic block by block, its fixed points and eigenvalues (MATH.md made runnable), simulation against the equations, and once boards are up, a real recording against the truth.
- [ ] **3D renders:** front, back and angled views of the assembled board, via `kicad-cli pcb render` (KiCad 9). These go at the top of each README, next to the badge. KiCad isn't on x1prime (Ubuntu's package is 7.0; the projects are KiCad 9). Render on the beelink, or install KiCad 9 from the KiCad PPA here (system change, ask first).
- [ ] **Photos and video** of the real boards drawing their attractors (`live.py` has a full-screen filming view).
- [ ] README tidy once rev 2 reaches full assembly (honest "today vs next revision" wording until then).

## Next boards
1. **Rössler with known dynamical noise:** step 1 done (`~/chaotic-rossler-circuit`, local repo). Waits for lessons from jerk rev 1.
2. **"Global weather on a circuit" (idea, Marty):** the Lorenz-96 model, Lorenz's 1996 toy atmosphere. N variables on a circle of latitude, x_i' = (x_{i+1} − x_{i−2}) x_{i−1} − x_i + F, chaotic at F = 8 for N ≥ 4 or so. It is the standard test bed for weather data assimilation and for ML weather emulators, which ties straight into the "validating learned emulators" direction in the paper. Each node is one integrator and one multiplier, so a ring of 5–8 identical cells makes a modular, tileable board. Its fixed point x_i = F is unstable with a whole spectrum of eigenvalues: a high-dimensional test of the benchmark. Check the literature for analog Lorenz-96 builds first.
