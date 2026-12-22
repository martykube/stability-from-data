# Reproductions

Published methods for finding unstable fixed points from data, re-implemented from their papers because no code was released. Each report states what the paper shows, what we ran, how the results compare, and where we had to choose settings the paper does not give.

| Paper | Method | Report |
|---|---|---|
| So et al., PRL 76, 4705 (1996); PRE 55, 5398 (1997) | Transform that concentrates data on unstable periodic orbits | [so-1996.md](so-1996.md) |
| Kobayashi et al., PRE 104, 044215 (2021) | Reservoir-computing model, then analysis of the model's fixed points | [kobayashi-2021.md](kobayashi-2021.md) |

TISEAN's `upo` program, which had code, is run directly ([`bench/estimators/tisean_upo.py`](../bench/estimators/tisean_upo.py)), built from the version maintained by the Dynamics and Neural Systems group at the University of Sydney.

These reproductions are part of the [stability-from-data](../README.md) benchmark, which is work in progress.
