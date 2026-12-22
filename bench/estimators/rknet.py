"""Integrator-embedded network (Rico-Martinez, Krischer, Kevrekidis, Kube & Hudson 1992, Chem. Eng. Comm. 118, 25-48;
Farber, Lapedes, Rico-Martinez & Kevrekidis 1993, arXiv:comp-gas/9305001).

A small network g learns the vector field itself: it is trained so that one fourth-order Runge-Kutta step of
dx/dt = g(x), of length h, carries each sample to the sample h later. The model is then an ODE, not a delay map, so
its fixed points and their eigenvalues are those of g: Newton on g from many starts, Jacobian by automatic
differentiation. Coordinates are standardized for training; eigenvalues are unchanged by that rescaling.

Departures from the 1993 paper, all to make it a fair modern baseline: Adam instead of plain backpropagation; tanh
units; the explicit RK4 form (their Fig. 1a), not the implicit one; a stride so the step h is a set fraction of
the mean period on finely sampled records; an ensemble of independently trained networks, whose spread is the
reported uncertainty. Settings are tuned on the development systems only, with the same effort as every method."""
import numpy as np, torch
from torch import nn


class Field(nn.Module):
    def __init__(self, d, width=32, depth=2):
        super().__init__(); L, n = [], d
        for _ in range(depth): L += [nn.Linear(n, width), nn.Tanh()]; n = width
        L.append(nn.Linear(n, d)); self.net = nn.Sequential(*L)

    def forward(self, x): return self.net(x)


def rk4(g, x, h):
    k1 = g(x); k2 = g(x + .5 * h * k1); k3 = g(x + .5 * h * k2); k4 = g(x + h * k3)
    return x + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)


class RKNet:
    def __init__(self, t, Y, stride=5, width=32, depth=2, epochs=300, batch=512, lr=3e-3, n_models=3, seed=0, threads=1):
        torch.set_num_threads(threads); Y = np.asarray(Y, float)
        self.mu, self.sd = Y.mean(0), Y.std(0); Z = (Y - self.mu) / self.sd
        self.h = float(np.median(np.diff(t))) * stride; self.d = Y.shape[1]; self.Z = Z
        X0 = torch.tensor(Z[:-stride], dtype=torch.float64); X1 = torch.tensor(Z[stride:], dtype=torch.float64)
        self.models, self.loss = [], []
        for m in range(n_models):
            torch.manual_seed(seed + m); g = Field(self.d, width, depth).double()
            opt = torch.optim.Adam(g.parameters(), lr=lr); sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
            n = len(X0); gen = torch.Generator().manual_seed(seed + m)
            for _ in range(epochs):
                perm = torch.randperm(n, generator=gen)
                for i in range(0, n, batch):
                    j = perm[i:i + batch]; opt.zero_grad()
                    loss = ((rk4(g, X0[j], self.h) - X1[j])**2).mean(); loss.backward(); opt.step()
                sched.step()
            with torch.no_grad(): self.loss.append(float(((rk4(g, X0, self.h) - X1)**2).mean()))
            self.models.append(g)

    def _jac(self, g, z):
        return torch.autograd.functional.jacobian(lambda v: g(v[None])[0], torch.tensor(z, dtype=torch.float64)).numpy()

    def _newton(self, g, z, iters=50, tol=1e-9, box=1.5):
        lo, hi = self.Z.min(0) - box * 0, self.Z.max(0)
        for _ in range(iters):
            with torch.no_grad(): f = g(torch.tensor(z[None], dtype=torch.float64))[0].numpy()
            J = self._jac(g, z)
            try: step = np.linalg.solve(J, -f)
            except np.linalg.LinAlgError: return None
            n = np.linalg.norm(step); step *= min(1., .5 / max(n, 1e-12)); z = z + step
            if np.linalg.norm(step) < tol: break
        rng = hi - lo
        if np.any(z < lo - .5 * rng) or np.any(z > hi + .5 * rng): return None
        with torch.no_grad(): r = float(np.linalg.norm(g(torch.tensor(z[None], dtype=torch.float64))[0].numpy()))
        return z if r < 1e-6 else None

    def candidates(self, n_starts=40, seed=0, radius=.2, min_votes=3):
        """Fixed points of the first model from n_starts data points, merged within radius (standardized units);
        those reached from at least min_votes starts. Each: (location, votes, eigenvalues of the ensemble mean
        Jacobian, ensemble spread of the eigenvalues)."""
        g0 = self.models[0]; rng = np.random.default_rng(seed); land = []
        for i in rng.choice(len(self.Z), n_starts, replace=False):
            z = self._newton(g0, self.Z[i].copy())
            if z is not None: land.append(z)
        C = []
        for z in land:
            for c in C:
                if np.linalg.norm(c[0] / c[1] - z) < radius: c[0] += z; c[1] += 1; break
            else: C.append([z.copy(), 1])
        out = []
        for s, v in sorted(C, key=lambda c: -c[1]):
            if v < min_votes: continue
            z = s / v; E = []
            for g in self.models:
                zz = self._newton(g, z.copy())
                J = self._jac(g, zz if zz is not None else z)
                E.append(np.sort_complex(np.linalg.eigvals(J)))
            E = np.array(E); e = E.mean(0)
            out.append((self.mu + self.sd * z, v, e, np.abs(E - e).max(0)))
        return out
