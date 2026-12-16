# Scope and schedule, 2026-12-15

**Scope is closed (Marty, 2026-12-15: "thats it. no more scope creep").** Run LQN and the other good models through three kinds of data, and report what happens, good or bad.

| Stage | Data | Truth |
|---|---|---|
| 1. Simulated | 59 development systems; then 31 held out + 90 at new parameters | Exact |
| 2. Cleanish experiment | Chaotic Jerk Circuit | From part values, after calibration |
| 3. Wild | ENSO; human ECG; one laser or chemical record (proposed) | None; published estimates at best |

**Methods (proposed final list):** simple linear local fit; LQN; So et al.; global cubic fit; Kobayashi reservoir; reservoir denoising followed by LQN.
**Proposed cuts:** neural ODEs and other extra learned models; Lorenz-96; any further wild data; a full Shilnikov analysis (report near-returns only).
New ideas go in a "next paper" list.

**Wild-data rule:** settings frozen beforehand. "No fixed point found" and "rates not reliable" are valid results.

## Schedule (first draft Fri 2027-01-29, confirmed by Marty 2026-12-15)

| By | Done |
|---|---|
| Fri Jan 8 | Methods tuned on development systems, frozen and committed. Boards assembled and powered up |
| Fri Jan 15 | Final simulated tests run once. Circuit calibrated and recorded (after the freeze) |
| Fri Jan 22 | Circuit and wild data analysed; all figures |
| Fri Jan 29 | Complete first draft |

Circuit late: write everything else and slot it in; hold the draft date unless boards arrive after Jan 15.

## Scope locked (Marty, 2026-12-15 evening)

Simulations -> jerk board + Lorenz board -> a few wild data sets. Periodic, steady and trending records are OUT of scope: the scanner only labels them "not our case" and stops (needed because it currently gives false A grades on them: results/easy-cases.txt). Changes from here only to fix issues that show up.
