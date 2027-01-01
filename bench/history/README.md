# bench/history: how we got here

Development scripts from before the freeze: the sweeps, the early LQN checks, the first So and `upo` comparisons, the
simulated jerk prediction, the Phase 1-2 quick checks (`smoke`, `p2_check*`) and the builders of the old interactive
LQN walk-through page (`walkthrough*`). Nothing in the scored runs uses them, and no frozen document relies on them; the dated notes
in `notes/results-*.md` tell their story, and their outputs are in `results/history/`.

They are kept as they last ran, not maintained. Most import the shared code in `bench/` and write to `../results/`, so to
rerun one, start from `bench/`: `cd bench && PYTHONPATH=. python history/<script>.py`. Its output lands in `results/`,
next to (not over) the copy in `results/history/`. A script may need the code as it was at the commit where it last
ran: `git log --follow bench/history/<script>.py` finds it.

What runs in the scored runs is in `bench/FROZEN_METHODS.md`; the development evidence each frozen choice rests on
stays in `bench/`.
