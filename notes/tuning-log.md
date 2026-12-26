# Tuning log: what each method was given (freeze item 7)

Drafted by Claude 2026-12-26, for Marty's review week. The paper should SHOW equal effort, not claim it: this table is
the evidence, and every line points at the table of results it came from. All tuning is on development systems only
(59 systems; 55 with three variables), records of 300 turns at 100 samples per turn, seed 3, noise 0 / 1 / 3 %, unless
noted. "Setting" = one combination of a method's knobs; "record" = one system at one noise level.

**Caveat carried from the evaluation plan:** sweeps 1-3 (Dec 14-15) used all 90 systems, before 31 were held out on
Dec 15. They led to LQN's quadratic fit and its first k. The held-out test protects later choices only; the 90 systems
at new parameters are the clean test (`notes/evaluation-plan.md`).

## Per method

| method | knobs searched | settings | development records | CPU-hours | chosen (proposed) | evidence |
|---|---|---|---|---|---|---|
| Straight-line local fit, LQN (design) | estimator form, smoothing, neighbours | 4 + 7 + 4 + 8 | 90 systems (sweeps 1-3), then 59 (smoothing) | 80 | quadratic fit, both-smoothing, window 13, hover | `results/sweep1-3.csv`, `results/smoothing.csv` |
| LQN, k (neighbours) | k 120-1920 refits, 3 rules | 5 k x 3 rules | 431 (59 systems x noise x 100/300/1000 turns) | n/r | long-record k, hybrid rule (item 1) | `results/k_rule.csv`, `notes/results-k-rule-2026-12-18.md` |
| LQN, one signal | embedding m 3/4 x lag 0.125-0.75 tau0 | 8 | 165 | n/r | m 3, lag 0.25 tau0 (Marty to confirm) | `results/embed_rule.csv` (PR #10) |
| So et al. | lag x neighbours x kappa; then matrix count | 16 (8 systems) + 24 + 6 | 16, then 165 | 4.0 (item 3) | lag 3, 60 neighbours, kappa 0.03, 60 matrices | `results/so-flow-tune.csv`, `results/so_tune.csv` (freeze/so-tune) |
| TISEAN upo | step x embedding m x v | 36 | 16 (8 systems) | n/r | growth settings | `results/upo-tune.csv` |
| Kevrekidis network | RK4 stride x width x epochs | 12 | 177 (59 systems) | ~26 (running) | after the sweep | `results/rknet_tune.csv` (freeze/rknet-tune, running 2026-12-26) |
| DynaMix (pretrained) | stride x context; readout rule x slow-point threshold scored from the same runs | 4 runs, 32 scored | 165 | 4.8 | stride 4, context 2000; both readouts reported | `results/dynamix_tune.csv`, `results/dynamix_trajectory_check.csv` (PR #12) |
| Kobayashi reservoir | **none beyond the reproduction** | 0 | Lorenz only | n/r | paper's settings | `results/kobayashi-lorenz.json` |
| Global cubic fit | **none** (polynomial order fixed at 3) | 0 | **Lorenz only** (Kobayashi controls) | n/r | order 3 | `results/kobayashi-controls.txt` |

n/r = run time not recorded in the table. CPU-hours count each run once (rows repeat per fixed point and per scored rule).

## Gaps for Marty to decide in review week

0. **Two listed methods have never run on the development systems:** the global cubic fit and the Kobayashi reservoir
   ran on Lorenz only. Without a development-system runner they cannot be scored on the held-out test on Jan 15.
   Proposed: a runner for each before Jan 4 (the cubic fit is quick; the reservoir is a night of compute), or drop
   them from the method list and say why.
1. **Unequal budgets.** So item 3 searched 30 settings on all 55 systems; TISEAN upo searched 36 settings but on only 8
   systems; the Kobayashi reservoir had no tuning at all. Options: (a) give upo and Kobayashi a 55-system sweep of the
   same size before Jan 4 (about a night of x1prime or an hour of AWS each), or (b) state the budgets as they are in
   the paper's tuning table. Proposed: (a) for upo (it is the classical baseline everyone cites); (b) for Kobayashi,
   whose paper fixes its settings, plus one sentence saying so.
2. **Run time not recorded** for the older tables (k rule, embedding, upo, early So). The paper's table can give
   settings x records, which every row has; CPU time where recorded.
3. **The k rule's grid edge** (c = 200 at the edge, noted Dec 18) is still open: report as a known limitation.

## Rule for the paper's tuning table

One row per method: knobs, settings tried, development records, chosen setting, and the file it came from. Budgets are
shown as they were, not equalised after the fact. Methods with no knobs say so.
