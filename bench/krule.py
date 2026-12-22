"""The k rule (frozen 2026-12-21 from bench/k_rule_analyse2.py on the 59 DEVELOPMENT systems): pick the number of
neighbours per fit from what the record shows. Target patch radius, in std units, grows with the noise estimate:
rho0 + c * sigma, rho0 = 0.75, c = 400; pick the k in KS whose k-th-neighbour radius at the point is closest.
sigma = median over coordinates of (raw - smoothed) std / smoothed std. k is capped at a fifth of the record.
Development result (all eigenvalues within 10%): 3% noise, 1000 turns 11% -> 59% (hindsight 70%); 1% noise, 1000
turns 35% -> 64%; clean records within the interval of fixed k 480 (1000 turns: 71% vs 75%)."""
import numpy as np
from estimators.local import Local

KS = (120, 240, 480, 960, 1920, 3840, 7680); RHO0 = .75; C = 400.


def noise_estimate(est, Y):
    h = (len(Y) - len(est.P)) // 2
    return float(np.median(np.std(Y[h:h + len(est.P)] - est.P, 0) / est.s))


def pick_k(t, Y, p, window=13, gap=25, est=None):
    Y = np.asarray(Y, float)
    est = est or Local(t, Y, k=480, theiler=gap, weight='gauss', fit='quad', deriv='both', window=window, settle='hover')
    sigma = noise_estimate(est, Y); target = RHO0 + C * sigma; k0 = est.k; best = None
    try:
        for k in KS:
            if k > len(Y) // 5: break
            est.k = k; r = float(est.neighbours(np.asarray(p, float))[0].max())
            if best is None or abs(r - target) < best[1]: best = (k, abs(r - target))
    finally: est.k = k0
    return best[0] if best else min(KS[0], len(Y) // 5)
