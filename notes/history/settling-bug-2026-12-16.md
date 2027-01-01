# Bug: searches that never settled were counted as answers (found 2026-12-16)

**Found by** the raw-signal cross-check between the LQN notebook and `bench/estimators/local.py`. The earlier check stepped the evaluation code with its own loop, so it went around the bug.

**The bug.** In `Local.iterate` and `LocalMap.iterate`, a search that used all 30 rounds was supposed to be rejected if its last step was over 1e-3 std. The code set `c = cn` before testing `cn - c`, so the step was always 0 and nothing was ever rejected.

**Effect.** Small on clean data, large with noise, where most searches never settle. Example, 40 starts, k=120: Lorenz at 1 % noise accepted 36, of which 4 had settled. Rossler at 1 % accepted 28, of which none had.

**Also fixed the same day:** a guess more than 50 std from the data now ends the search; and `neighbours()` now looks further out when it comes up short of k (it returned 92-103 instead of 120 at a few Lorenz and Rossler points at 200 samples per period).

**Results made with the bug, to be rerun before they are quoted:** sweep 1-3, scan-dev, predictor, window-check, easy-cases, jerk-prediction, lorenz-board-noise (which also had its own copy of the short-neighbour bug), and the LQN rows of kobayashi-lorenz and its controls. Draft sections 5.x quote sweep numbers. Not affected: jerk-reach (own loop, written correctly), the LQN notebook, the explainer page, so-ikeda (own code), neighbour-rule and linear-vs-quad (they step the fit themselves).
