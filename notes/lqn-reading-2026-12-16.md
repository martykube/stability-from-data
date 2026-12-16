# Marty's LQN read-through, 2026-12-16 (dictated, cleaned)

Page fixes made: time series first, then phase space; "region of interest"; neighbor rule spelled out; the fit written as equations; 1-D and 2-D linear/quadratic figures; step 4 in Marty's words.

For the paper (Marty's framing): find independent trajectories that visit nearby, then pick representative samples from each. Not just "nearest neighbors".

To test before the Jan 8 freeze (development systems only): how to pick the representative points.
- Current rule: closest first, then only points more than 1/4 turn in time from all chosen. The 1/4 turn was picked by hand.
- Far from the point this gives a spoke across the loops, not a ball.
- First look, Rossler only (results/neighbour-rule.txt): plain nearest fails at 1% noise; 1/4 and 1/2 turn are close to each other; no spacing rescues the real eigenvalue, and the full search rarely settles.
- Straight vs curved fit, clean Rossler (results/linear-vs-quad.txt): curved locates ~70x closer; real eigenvalue -8.1 straight, -4.6 curved, true -5.69.
