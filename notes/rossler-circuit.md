# A third board: Rössler circuit with controlled noise (proposal, 2026-12-25)

Status: idea, worth starting. **Not a blocker** for paper 1 (draft 2026-01-29). Would become the repo `chaotic-rossler-circuit`, built like the other two.

## Why a third board

1. **The noise axis is the gap.** Measurement noise can be added to any recording in software. *Dynamical* noise (noise inside the equations, which moves the state) cannot: on hardware it has to be injected into the circuit. Neither the jerk board nor the Lorenz board can do that. A board with a known, switchable, calibrated noise input gives the benchmark a variable we can set on real hardware: dynamical noise of known amplitude and spectrum.
2. **A different kind of saddle.** At the classic parameters (a = b = 0.2, c = 5.7) the Rössler attractor spirals outward from the neighbourhood of its inner saddle focus, so the trajectory visits that fixed point's neighbourhood often. Lorenz's saddle at the origin is visited rarely. That gives us a well-visited saddle against a rarely-visited one, which bears directly on the identifiability argument (Gallo et al. 2026) and on the pretraining hypothesis.
3. **Simple.** It has one product term (xz), so one AD633 multiplier, against two on the Lorenz board.
4. **Lineage.** Rössler is Marty's 1993 co-author (the "superfat" attractor). A dedication to Otto Rössler on the back, as the Lorenz board carries one to Edward Lorenz.

## Design sketch

- **Core:** three op-amp integrators and one AD633 for xz. Supply ±15 V (same A0515S module and multiplier headroom reasoning as the Lorenz board).
  - Alternative: a piecewise-linear Rössler (Carroll 1995 style), with no multiplier. Its truth comes exactly from component values, like the jerk board's. Trade-off: it isn't the textbook equations. **Decide in simulation.**
- **Noise injection:**
  - Pico 2 generates seeded pseudo-random noise and outputs it through an external DAC (e.g. MCP4822 over SPI; PWM if a filter is good enough).
  - The noise is low-pass filtered and summed through a resistor into one integrator input. A second input is optional, to test noise entering different variables.
  - An analog switch turns it off for clean runs.
  - Amplitude: DAC scaling, plus a digital pot for range.
  - **Key property: the noise is known exactly.** Same seed, same sequence, and the firmware can stream the injected values alongside X, Y, Z. That gives a recording whose dynamical-noise realization is known: a test no simulation-only benchmark offers on hardware.
- **No hand soldering:** design for full JLC assembly from the start: an SMT supply module (or JLC through-hole assembly), and the Pico 2 mounted by its castellated edge as an SMT part. The other two boards still need a few parts soldered by hand; this one should arrive ready to plug in.
- **Calibration:** reuse the Lorenz board's freeze-and-release scheme (switches hold two signals and release the third) to measure each equation. Calibrate the noise path with a step input.
- **Reuse:** Pico 2 firmware and USB protocol, `capture.py`, `live.py`, `fit_cal.py`, the KiCad generator scripts (`gen_sch.py`, `gen_pcb.py`, `export_jlc.py`), the badge, and the JLC flow.

## Steps (in order, each small)

1. ngspice model of the core plus noise path. Check the attractor, fixed points against MATH.md, and the noise level that is usable before the attractor changes shape. Settle the AD633-versus-piecewise-linear question.
2. MATH.md: fixed points and eigenvalues, step by step, as for the other boards.
3. Schematic and PCB through the generator scripts; DRC and ERC; JLC files.
4. Firmware: add the DAC noise output and a mode that streams the noise channel.
5. Order 5 boards (~$100–150 assembled, judging by the other two; 1–2 weeks).

**Decision (Marty, 2026-12-25):** yes to the Rössler board. Sequence: bring up jerk rev 1 first, write down what it teaches, then start the design. SPICE work (step 1) as resources allow. **Timing:** start step 1 any time as background work. Hold the order until the jerk and Lorenz boards are up (from 2026-12-27), so their lessons go into the third design. Natural home: paper 2 (noise and pretraining on hardware); optional extra system for paper 1 if ready.
