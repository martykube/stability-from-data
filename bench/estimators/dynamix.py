"""DynaMix (Hemmer & Durstewitz 2025), a pretrained mixture of almost-linear RNN experts, used zero-shot: no
training, only a context window from the record. Code: github.com/DurstewitzLab/DynaMix-python (GPL-3.0), used
from an external checkout (~/ext/DynaMix-python, commit 39cc555), not vendored. Weights: Hugging Face
'dynamix-3d-alrnn-v1.0' (10,256 parameters).

The model is a map on a latent state z (M = 30 dims; the first N = 3 are the observation in standardized units):
    z_{t+1} = F(z_t) = sum_i w_i(z_t; context) E_i(z_t),
with piecewise-linear experts E_i and gating weights w_i that depend on z through softmaxes, so F is smooth, not
piecewise linear, and SCYFI's exact enumeration does not apply.

Finding (2026-12-26, Lorenz, development system): F has no exact fixed point near the system's fixed points, only
slow points, where |F(z) - z| has a small nonzero minimum (0.09 near C-, 0.15-0.2 std units from it). So we use
slow-point analysis (Sussillo & Barak 2013, Neural Comput. 25, 626), the standard tool for trained RNNs: minimize
|F(z) - z| (Levenberg-Marquardt, exact Jacobian by autodiff) from states on the model's own free run, keep minima
whose residual is below slow_frac times the model's median step size, and linearize there.

Parameters (frozen 2026-12-29 as `bench/METHODS.md` section 2, row 10: stride 4, context 2000, select 'observed',
slow_frac 0.2, gate noise off; every setting scored 0 % in development):
  1. slow_frac: how slow counts as a fixed point, as a fraction of the model's median step.
  2. select: which N of the M eigenvalues count: 'slowest' (largest |mu|) or 'observed' (eigenvectors with the
     largest share in the observed coordinates).
  3. gate_noise: the gate's training noise off (deterministic) or averaged over draws.
Eigenvalues: mu of DF at the slow point; continuous time lambda = log(mu) / dt, dt the step the model takes.
Uncertainty: the spread over n_windows context windows from the record (each its own zero-shot run)."""
import copy, os, sys
import numpy as np, torch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pinned
pinned.use('dynamix')
MODEL_ID = 'dynamix-3d-alrnn-v1.0'
_MODEL = None


def load():
    global _MODEL
    if _MODEL is None:
        import pinned
        m = pinned.dynamix(MODEL_ID)
        m = copy.deepcopy(m).double().eval()
        with torch.no_grad(): m.gating_network.sigma.zero_()   # deterministic gate
        for p in m.parameters(): p.requires_grad_(False)
        _MODEL = m
    return _MODEL


class DynaMixFP:
    def __init__(self, t, Y, context=2000, stride=1, n_windows=3, threads=1):
        torch.set_num_threads(threads); Y = np.asarray(Y, float)
        self.m = load(); self.N, self.M = self.m.N, self.m.M
        if Y.shape[1] != self.N:
            raise ValueError(f'record has {Y.shape[1]} coordinates; the model expects {self.N}')
        Ys = Y[::stride]
        self.dt = float(np.median(np.diff(t))) * stride
        self.mu, self.sd = Ys.mean(0), Ys.std(0); self.Z = (Ys - self.mu) / self.sd
        n = len(self.Z) // context
        if n < 1: raise ValueError(f'record too short: {len(self.Z)} samples after stride, context {context}')
        # windows evenly spread over the record, so they see different parts of the attractor
        starts = np.linspace(0, len(self.Z) - context, min(n_windows, n)).astype(int)
        self.windows = []
        for s in starts:
            ctx = torch.tensor(self.Z[s:s + context, None, :], dtype=torch.float64)
            with torch.no_grad(): pre = self.m.precompute_cnn(ctx)
            self.windows.append((ctx, pre))

    def F(self, z, w=0):
        ctx, pre = self.windows[w]
        return self.m(z[:, None], ctx, precomputed_cnn=pre)[:, 0]

    def lift(self, x):
        """Observation (standardized) -> latent state, as DynaMixForecaster._init_latent_state does it."""
        x = torch.tensor(x, dtype=torch.float64)
        z = x @ self.m.B; z[:self.N] = x
        return z

    def _jac(self, z, w):
        return torch.autograd.functional.jacobian(lambda v: self.F(v, w), z).numpy()

    def free_run(self, w=0, n=4000, burn=500, every=50):
        """Latent states the model visits on its own, started from the record."""
        z = self.lift(self.Z[len(self.Z) // 3]); S = []
        with torch.no_grad():
            for k in range(n):
                z2 = self.F(z, w)
                if not torch.isfinite(z2).all(): break       # the free run blew up: keep the states before it
                if k >= burn and k % every == 0: S.append(z2.numpy().copy())
                z = z2
        S = np.array(S).reshape(-1, self.M)
        if len(S) == 0: return S, np.nan
        with torch.no_grad():
            speed = np.median([np.linalg.norm((self.F(torch.tensor(v), w) - torch.tensor(v)).numpy()) for v in S])
        return S, speed

    def slow_point(self, z0, w):
        from scipy.optimize import least_squares
        f = lambda v: (self.F(torch.tensor(v), w) - torch.tensor(v)).detach().numpy()
        jac = lambda v: self._jac(torch.tensor(v), w) - np.eye(self.M)
        r = least_squares(f, z0, jac=jac, method='lm', max_nfev=400, xtol=1e-12, ftol=1e-12)
        return r.x, float(np.linalg.norm(r.fun))

    def eig(self, z, w, select='slowest'):
        mu, V = np.linalg.eig(self._jac(torch.tensor(z), w))
        if select == 'slowest': order = np.argsort(-np.abs(mu))
        elif select == 'observed':
            share = np.linalg.norm(V[:self.N], axis=0) / np.linalg.norm(V, axis=0); order = np.argsort(-share)
        else: raise ValueError(select)
        keep = mu[order][:self.N]
        return np.sort_complex(np.log(keep.astype(complex)) / self.dt)

    def candidates(self, n_starts=40, seed=0, radius=.2, min_votes=3, slow_frac=.1, select='slowest'):
        """Same contract as RKNet.candidates, plus the slow-point residual: (location, votes, mean eigenvalues over
        windows, spread over windows, residual / median step)."""
        S, speed = self.free_run(0); rng = np.random.default_rng(seed)
        land = []
        if len(S) == 0 or not np.isfinite(speed): return []   # no usable free run: nothing found (scored as a miss)
        for i in rng.choice(len(S), min(n_starts, len(S)), replace=False):
            try: z, res = self.slow_point(S[i], 0)
            except ValueError: continue                          # non-finite residual along the way
            if not np.isfinite(res): continue
            x = z[:self.N]; lo, hi = self.Z.min(0), self.Z.max(0); rg = hi - lo
            if res < slow_frac * speed and np.all(x > lo - .5 * rg) and np.all(x < hi + .5 * rg): land.append((z, res))
        C = []
        for z, res in land:
            for c in C:
                if np.linalg.norm(c[0][:self.N] / c[1] - z[:self.N]) < radius: c[0] = c[0] + z; c[1] += 1; c[2] = min(c[2], res); break
            else: C.append([z.copy(), 1, res])
        out = []
        for s, v, res in sorted(C, key=lambda c: -c[1]):
            if v < min_votes: continue
            z = s / v; E = []
            for w in range(len(self.windows)):
                zz, _ = self.slow_point(z, w)
                E.append([self.eig(zz, w, sl) for sl in (select if isinstance(select, (list, tuple)) else [select])])
            E = np.array(E)                      # (windows, selections, N)
            e = E.mean(0); sp = np.abs(E - e).max(0)
            if not isinstance(select, (list, tuple)): e, sp = e[0], sp[0]
            out.append((self.mu + self.sd * z[:self.N], v, e, sp, res / speed))
        return out
