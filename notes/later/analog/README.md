# dysts in analog: which systems can be built (first pass, 2026-12-28)

Next paper, not paper 1. `bin_systems.py` reads each dysts 1.0 flow's right-hand side from its source and sorts it
by the circuit parts it would need; `bins.csv` has one row per system. A first pass by pattern-matching the source:
every system picked for a board gets read by hand (parameter ranges, time-scale spread, how the nonlinearity is built).

| Bin | Parts beyond integrators and summers | Systems |
|---|---|---|
| Polynomial | analog multipliers, one per product term (as the Lorenz board) | 107 (91 of them 3-D) |
| Piecewise-linear | precision rectifiers, comparators (as the jerk board) | 6: CarrollRossler, Chua, DengLoladze, DoubleScrollJerk, LinzSprott, WienBridge |
| Smooth functions | trig 40, division by the state 19, exp/log 15, tanh 3, mixed 15 | 92 |
| Not parsed | state passed as one array (Lorenz96, networks, flows); by hand | 17 |

dysts 1.0 has no delay equations (removed after 0.99).

**The first 50 are easy.** 76 systems are 3-D, autonomous, polynomial and need at most 3 multipliers; with the 6
piecewise-linear ones that is 82 candidates from the two bins the jerk and Lorenz boards already proved. Multipliers
needed, polynomial systems: 1 product 28, 2 products 34, 3 products 28, more than 3: 17.
Next easiest: the 18 3-D systems whose only smooth function is tanh (a differential pair) or exp/log (transistor
log/antilog cells).

**One board, many systems.** Most of the 82 are three integrators, up to three multipliers and a set of weighted
sums: the same circuit with different gains and wiring. A single configurable board (three integrators, three
multipliers, a switch matrix and digitally set gains, an analog computer on a card) could be mass-produced once and
set up as any of them, instead of 50 separate designs. Each setting would still get its own calibration and answer key.

Checks before trusting a bin: dynamic range (parameters spanning decades, e.g. stiff neuron and chemistry models),
time-scale spread (slow-fast systems need very different integrator constants), and whether the attractor fits in
the supply rails after scaling.
