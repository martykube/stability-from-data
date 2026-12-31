"""LQN, the primary method (bench/FROZEN_METHODS.md, method 2): the one definition every script calls.

  1. Where to look: the patch detector (scan.find_candidates), k0 neighbours, `starts` Newton starts, Gaussian weights,
     local quadratic, settle 'hover'; keep candidates with at least `votes` agreeing starts.
  2. For each candidate: neighbourhood size by the frozen k rule (krule.pick_k), refit the local quadratic there, one
     Newton step from the candidate (kept if the step fails), and the eigenvalues of the fitted Jacobian at that point.

Settings are in samples, so the caller passes the window and Theiler gap for its sampling: derivative window 5 and gap 7
at 25 samples a turn (the pipeline after stride 4), window 13 and gap 25 on the full-resolution records the one-signal
sweeps used. Returns [(point, votes, eigenvalues)], one per kept candidate; [] when nothing passes.
"""
import numpy as np

from estimators.local import Local
from krule import pick_k
from scan import find_candidates

K0, STARTS, VOTES = 480, 40, 3


def candidates(Y, dt, window, gap, k0=K0, starts=STARTS, votes=VOTES):
    """Step 1: the patch detector's candidates with at least `votes` agreeing starts, as (point, votes)."""
    return [c for c in find_candidates(Y, dt, window, k0, gap, starts, 0, settle='hover') if c[1] >= votes]


def refine(Y, dt, C, window, gap, k0=K0):
    """Step 2 for candidates C = [(point, votes)]: k rule, local quadratic refit, one Newton step, eigenvalues."""
    t = np.arange(len(Y)) * dt; out = []
    if not C: return out
    fit = dict(theiler=gap, weight='gauss', fit='quad', deriv='both', window=window, settle='hover')
    base = Local(t, Y, k=k0, **fit)
    for p, v in C:
        e = Local(t, Y, k=pick_k(t, Y, p, window, gap, est=base), **fit)
        r = e.iterate(p); q = r[0] if r is not None else p
        out.append((q, v, np.linalg.eigvals(e.fit_affine(q)[0])))
    return out


def lqn(Y, dt, window, gap, k0=K0, starts=STARTS, votes=VOTES):
    """The whole method on a record Y (n x d) sampled every dt: [(point, votes, eigenvalues)]."""
    return refine(Y, dt, candidates(Y, dt, window, gap, k0, starts, votes), window, gap, k0)
