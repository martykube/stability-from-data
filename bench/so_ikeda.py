"""Reproduce Fig. 3 of So et al., PRL 76, 4705 (1996): Ikeda map, scalar series, 1024 points, delay dimension 2, kappa 5,
20 amplitude-adjusted Fourier surrogates. Written from the paper's Eq. 4. Usage: so_ikeda.py [n_trials] [n_random_matrices]"""
import sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.optimize import fsolve
A, B = 0.9, 6.0

def step(u, v):
    t = 0.4 - B / (1 + u * u + v * v); return 1 + A * (u * np.cos(t) - v * np.sin(t)), A * (u * np.sin(t) + v * np.cos(t))

def ikeda(n, rng):
    u, v = rng.uniform(0, .5, 2); out = np.empty(n)
    for i in range(n + 500):
        u, v = step(u, v)
        if i >= 500: out[i - 500] = u
    return out

def truth():
    p = fsolve(lambda p: np.array(step(*p)) - p, (.53, .25), xtol=1e-13); h = 1e-6
    J = np.array([(np.array(step(*(p + d))) - np.array(step(*(p - d)))) / (2 * h) for d in h * np.eye(2)]).T
    return p[0], np.sort(np.linalg.eigvals(J).real), np.linalg.eigvals(J)

def aaft(x, rng):
    n = len(x); r = x.argsort().argsort(); g = np.sort(rng.standard_normal(n))[r]
    F = np.fft.rfft(g); ph = np.exp(2j * np.pi * rng.random(len(F))); ph[0] = 1; ph[-1] = 1
    return np.sort(x)[np.fft.irfft(F * ph, n).argsort().argsort()]

def so(x, rng, kappa=5., n_rand=1000, d=2):
    """PRL Eq. 4. Returns all transformed points, the index of the source point, and the unperturbed Jacobians."""
    z = np.stack([x[d - 1 - j:len(x) - j] for j in range(d)], 1)               # z_n = (x_n, x_n-1, ...)
    n = np.arange(d, len(z) - 1); dz = np.diff(z, axis=0)                        # dz[i] = z[i+1] - z[i]
    M = np.stack([dz[n - 1 - j] for j in range(d)], 1); r = np.stack([dz[n - j][:, 0] for j in range(d)], 1)
    ok = np.abs(np.linalg.det(M)) > 1e-12; n, M, r = n[ok], M[ok], r[ok]
    S0 = np.zeros((len(n), d, d)); S0[:, 0] = np.linalg.solve(M, r[..., None])[..., 0]; S0[:, 1:, :-1] = np.eye(d - 1)
    nrm = np.abs(z[n + 1] - z[n]).sum(1); out = []
    for _ in range(n_rand):
        S = S0 + kappa * rng.uniform(-1, 1, (len(n), d, d)) * nrm[:, None, None]
        out.append(np.linalg.solve(np.eye(d) - S, (z[n + 1] - np.einsum('nij,nj->ni', S, z[n]))[..., None])[..., 0])
    return np.array(out), z[n], S0

def density(zh, lo, hi, bins, tube):
    """1-D density along the diagonal, from points within `tube` of it (PRE sec. II D)."""
    q = zh.reshape(-1, zh.shape[-1]); m = np.abs(q - q.mean(1, keepdims=True)).max(1) < tube
    return np.histogram(q[m].mean(1), bins, (lo, hi))[0] / len(q) / ((hi - lo) / bins)

def trial(a):
    eps, seed, n_rand = a; rng = np.random.default_rng(seed); x0 = ikeda(1024, rng); rad = np.ptp(x0) / 2
    x = x0 + eps * rad * rng.uniform(-1, 1, 1024); lo, hi = x.min(), x.max(); bins = 100; tube = .02 * rad * 2
    c = (np.arange(bins) + .5) * (hi - lo) / bins + lo
    zh, z, S0 = so(x, rng, n_rand=n_rand); rho = density(zh, lo, hi, bins, tube)
    sur = np.array([density(so(aaft(x, rng), rng, n_rand=n_rand)[0], lo, hi, bins, tube) for _ in range(20)]); mean = sur.mean(0)
    W = (rho - mean).max(); k = (rho - mean).argmax(); Ws = (sur - mean).max(1)
    land = (np.abs(zh - c[k]).max(2) < tube * 1.5).mean(0); sel = land > 0
    S = np.average(S0[sel], axis=0, weights=land[sel]) if sel.any() else np.full((2, 2), np.nan)
    near = np.argsort(np.abs(z - c[k]).max(1))[:30]; S2 = np.median(S0[near], 0)
    return eps, c[k], W / Ws.mean(), (W - Ws.mean()) / Ws.std(), W > Ws.max(), np.sort(np.linalg.eigvals(S).real) if np.isfinite(S).all() else np.full(2, np.nan), np.sort(np.linalg.eigvals(S2).real)

if __name__ == '__main__':
    n, R = (int(v) for v in (sys.argv[1:] + ['24', '500'][len(sys.argv) - 1:])); xs, ev, evc = truth()
    print(f'TRUE fixed point {xs:.4f} (paper 0.53), eigenvalues {evc.round(3)};  {n} trials, {R} random matrices')
    with ProcessPoolExecutor(14) as ex:
        res = list(ex.map(trial, [(e, 100 + s, R) for e in (0., .15, .5) for s in range(n)]))
    for e in (0., .15, .5):
        q = [r for r in res if r[0] == e]; loc = np.array([r[1] for r in q]); hit = np.abs(loc - xs) < .06
        print(f'noise {e:4.2f} of radius: tallest peak at the true point {hit.mean():4.0%} | median location {np.median(loc):.3f} | above all 20 surrogates {np.mean([r[4] for r in q]):4.0%} | '
              f'peak/surrogate {np.median([r[2] for r in q]):5.1f}x, {np.median([r[3] for r in q]):5.1f} sigma')
        for lab, j in (('averaged over points landing in the peak', 5), ('median over points starting near it', 6)):
            E = np.array([r[j] for r, h in zip(q, hit) if h])
            if len(E): print(f'      eigenvalues, {lab}: median {np.nanmedian(E, 0).round(2)}  (true {ev.round(2)})')
