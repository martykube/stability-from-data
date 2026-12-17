"""So et al. (PRL 76, 4705, 1996; PRE 55, 5398, 1997) fixed-point transform, for maps and for sampled flows. Walk-through: notebooks/so_transform.ipynb.

For a map z -> F(z):  S_n = local slope matrix at z_n;  zhat_n = (I - S)^-1 (z_{n+1} - S z_n)  with  S = S_n + kappa |z_{n+1} - z_n| R, R random.
Points near a fixed point land on it whatever R is, so landings pile up there. Location = densest pile. Stability = average S_n over the points
that land in the pile (the papers' recipe). FLOWS ARE OUR EXTENSION: the map is "lag samples later", applied at every sample, and flow
eigenvalues are log(mu) / tau.
slopes: 'successive' (PRL: d + 1 differences in a row) or an integer M (PRE II E: least squares over the M nearest neighbours in space)."""
import numpy as np
from scipy.spatial import cKDTree


def slopes_successive(Z, lag):
    d = Z.shape[1]; D = Z[lag:] - Z[:-lag]; n = np.arange((d) * lag, len(Z) - lag)
    A = np.stack([D[n - (j + 1) * lag] for j in range(d)], 1); B = np.stack([D[n - j * lag] for j in range(d)], 1)     # B_j = S A_j, rows
    sv = np.linalg.svd(A / Z.std(0), compute_uv=False); ok = sv[:, -1] > 1e-6 * sv[:, 0]
    return n[ok], np.linalg.solve(A[ok], B[ok]).transpose(0, 2, 1)


def slopes_neighbours(Z, lag, M, gap, n):
    """Least squares line through the M nearest neighbours of z_n (one per pass) and where each goes lag samples later."""
    s = Z.std(0); T = cKDTree(Z[:-lag] / s); out = []; keep = []
    for i in n:
        m = min(len(Z) - lag, M * 40); d, j = T.query(Z[i] / s, m); got = []; blocked = set()
        for q in j:
            if q // gap not in blocked: got.append(q); blocked |= {q // gap - 1, q // gap, q // gap + 1}
            if len(got) == M: break
        got = np.array(got); w = np.ones(len(got))
        X = np.c_[np.ones(len(got)), Z[got] - Z[i]]; C = np.linalg.lstsq(X, Z[got + lag], rcond=None)[0]; out.append(C[1:].T); keep.append(i)
    return np.array(keep), np.array(out)


def transform(Z, lag=1, kappa=5., n_rand=100, rng=None, slopes='successive', gap=25, use=None):
    """Returns landings (n_rand, n, d), source indices, slope matrices."""
    rng = rng or np.random.default_rng(0); d = Z.shape[1]; s = Z.std(0)
    if slopes == 'successive':
        n, S0 = slopes_successive(Z, lag)
        if use and len(n) > use: q = np.sort(rng.choice(len(n), use, replace=False)); n, S0 = n[q], S0[q]
    else:
        n = np.sort(rng.choice(len(Z) - lag, min(use or len(Z) - lag, len(Z) - lag), replace=False)); n, S0 = slopes_neighbours(Z, lag, slopes, gap, n)
    U = Z / s; S1 = S0 / s[:, None] * s; size = np.abs(U[n + lag] - U[n]).sum(1)                      # work in std units
    out = np.empty((n_rand, len(n), d))
    for r in range(n_rand):
        W = S1 + kappa * rng.uniform(-1, 1, (len(n), d, d)) * size[:, None, None]
        out[r] = np.linalg.solve(np.eye(d) - W, (U[n + lag] - np.einsum('nij,nj->ni', W, U[n]))[..., None])[..., 0]
    return out * s, n, S0


def piles(Z, landings, n, S0, tau=None, top=5, radius=.1, seed=0):
    """Densest piles, as candidates [(point, landings in the pile as a share, eigenvalues)]; flow eigenvalues if tau is given."""
    s = Z.std(0); L = (landings / s).reshape(-1, Z.shape[1]); who = np.tile(np.arange(len(n)), len(landings)); near = cKDTree(Z / s).query(L, distance_upper_bound=1.)[0] < 1
    L, who = L[near], who[near]; out = []
    if not len(L): return out
    T = cKDTree(L); q = L[np.random.default_rng(seed).choice(len(L), min(6000, len(L)), replace=False)]; c = T.query_ball_point(q, radius, return_length=True).astype(float)
    for _ in range(top):
        j = c.argmax()
        if c[j] <= 0: break
        i = T.query_ball_point(q[j], radius); p = L[i].mean(0); i = T.query_ball_point(p, radius)
        if not i: c[j] = 0; continue
        w = np.bincount(who[i], minlength=len(n)); mu = np.linalg.eigvals(np.average(S0, axis=0, weights=w)).astype(complex)
        out.append((L[i].mean(0) * s, len(i) / landings[..., 0].size, np.log(mu) / tau if tau else mu)); c[np.linalg.norm(q - q[j], axis=1) < 3 * radius] = 0
    return out
