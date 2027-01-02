"""PROVISIONAL So et al. (PRL 76, 4705; PRE 55, 5398) fixed-point transform, first written from the known idea;
COMPARED with both papers 2026-12-16, differences NOT yet fixed: see notes/history/so-kobayashi-vs-papers-2026-12-16.md. For a map z -> F(z) in d dimensions, at each n:
  S_n = [dz_{n+1} ... dz_{n+d}] [dz_n ... dz_{n+d-1}]^-1  + kappa * R.(z_{n+1} - z_n),  R a random tensor
  zhat_n = (I - S_n)^-1 (z_{n+1} - S_n z_n)
Points in the linear neighbourhood of a fixed point map onto it for every R, so zhat piles up there; averaging
over R smears the spurious peaks. Location = density peak; stability = median S_n over points near the peak."""
import numpy as np
from scipy.spatial import cKDTree


def transform(Z, n_rand=50, kappa=1.0, seed=0, lag=1):
    """lag: steps per map iteration. For a flow the map is the time-(lag*h) map, applied at every sample."""
    rng = np.random.default_rng(seed); N, d = Z.shape
    D = Z[lag:] - Z[:-lag]; m = N - (d + 1) * lag
    A = np.stack([D[j * lag:j * lag + m] for j in range(d)], axis=2)
    B = np.stack([D[(j + 1) * lag:(j + 1) * lag + m] for j in range(d)], axis=2)
    sd = Z.std(0); sv = np.linalg.svd(A / sd[None, :, None], compute_uv=False)
    ok = sv[:, -1] > 1e-6 * np.maximum(sv[:, 0], 1e-300)
    idx = np.flatnonzero(ok); S0 = B[ok] @ np.linalg.inv(A[ok])
    out, src = [], []
    for r in range(n_rand):
        R = kappa * rng.uniform(-1, 1, (d, d, d)) if r else np.zeros((d, d, d))
        S = S0 + np.einsum('ijk,nk->nij', R, D[idx] / sd)
        M = np.eye(d) - S
        good = np.abs(np.linalg.det(M)) > 1e-9
        zh = np.linalg.solve(M[good], (Z[idx + lag][good] - np.einsum('nij,nj->ni', S[good], Z[idx][good]))[..., None])[..., 0]
        out.append(zh); src.append(np.flatnonzero(good))
    return np.concatenate(out), np.concatenate(src), idx, S0


def peaks(Z, top=3, radius=0.03, **kw):
    zh, src, idx, S0 = transform(Z, **kw); sd = Z.std(0); lo, hi = Z.min(0), Z.max(0)
    inside = np.all((zh >= lo) & (zh <= hi), axis=1); zh, src = zh[inside], src[inside]
    base = cKDTree(Z / sd); T = cKDTree(zh / sd)
    q = zh[np.random.default_rng(1).choice(len(zh), min(8000, len(zh)), replace=False)]
    c = T.query_ball_point(q / sd, radius, return_length=True).astype(float)
    res = []
    for _ in range(top):
        j = c.argmax(); near = T.query_ball_point(q[j] / sd, radius)
        x = np.median(zh[near], axis=0)
        # stability: transitions that START close to the estimated fixed point
        dist = np.linalg.norm((Z[idx] - x) / sd, axis=1); w = np.argsort(dist)[:50]
        res.append((x, np.linalg.eigvals(np.median(S0[w], axis=0)), int(c[j])))
        c[np.linalg.norm((q - q[j]) / sd, axis=1) < 5 * radius] = 0
    return res
