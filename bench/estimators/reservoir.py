"""Reservoir computer after Kobayashi, Nakai, Saiki & Tsutsumi 2021 (PRE 104, 044215), generalized from
bench/kobayashi.py (their Lorenz reproduction) to any record. Settings STATED in the paper and kept: N 2000,
spectral radius 0.99, leak alpha 0.3, ridge beta 0.002; input = output = (state now, state one delay back).
Their delay was 0.11 time units on Lorenz, about 0.15 of a turn: here lag = 0.15 turn in samples. NOT stated in the
paper, chosen as in kobayashi.py: A sparse uniform (20 per row); W_in uniform[-sig, sig] on inputs divided by
their std; sig picked from (0.03, 0.1, 0.3, 1) by free-run forecast time on the last 20 % of the record (never by
the truth); the model trained on the first 80 %.
Readouts (bench/reservoir_check.py): exact fixed points of the closed-loop map (Newton, as kobayashi.py), and
trajectories (a long free run, or short forecasts from the reservoir driven by the true history) for LQN or SINDy."""
import numpy as np, scipy.sparse as sp, scipy.linalg as sl

N, RHO, AL, BETA, SIGS = 2000, 0.99, 0.3, 0.002, (0.03, 0.1, 0.3, 1.0)
TN = 0.01  # training noise on the driving inputs, std units; frozen (Marty, 2026-12-28), results/reservoir_trainnoise.txt


class Reservoir:
    def __init__(self, sig, lag, sd, seed=0):
        g = np.random.default_rng(seed); A = sp.random(N, N, 20 / N, 'csr', random_state=g, data_rvs=lambda k: g.uniform(-1, 1, k))
        self.A = A * (RHO / abs(sp.linalg.eigs(A, k=1, return_eigenvectors=False, ncv=60)[0]))
        self.Win = g.uniform(-sig, sig, (N, 6)); self.sd = np.r_[sd, sd]; self.lag = lag; self.d = len(sd)

    def step(self, r, u): return (1 - AL) * r + AL * np.tanh(self.A @ r + self.Win @ u)

    def U(self, Y):
        """Input at sample s (s >= lag): (Y_s, Y_{s-lag}) in std units; row i is sample i + lag."""
        return np.c_[Y[self.lag:], Y[:-self.lag]] / self.sd

    def train(self, Y, washout=2000, chunk=4000, tn=0.0, seed=0):
        """Ridge fit of the next input. tn > 0: Gaussian noise of tn std added to the driving inputs only (targets
        clean), the training-noise regularization tested in bench/reservoir_check.py (TRAIN_NOISE)."""
        U = self.U(Y); Ui = U + tn * np.random.default_rng(seed + 1).standard_normal(U.shape) if tn else U; r = np.zeros(N); G = np.zeros((N, N)); K = np.zeros((N, 6)); B, V = [], []
        for t in range(len(U) - 1):
            r = self.step(r, Ui[t])
            if t >= washout: B.append(r); V.append(U[t + 1])
            if len(B) == chunk or (t == len(U) - 2 and B):
                M = np.array(B); G += M.T @ M; K += M.T @ np.array(V); B, V = [], []
        self.W = sl.solve(G + BETA * np.eye(N), K, assume_a='pos').T; self.r = r
        return self

    def free(self, r, n):
        out = np.empty((n, self.d)); W = self.W
        for i in range(n):
            u = W @ r; out[i] = u[:self.d]; r = self.step(r, u)
        return out * self.sd[:self.d], r

    def valid_time(self, Y, warm=1500, ahead=1000, nseg=10):
        """Median number of samples a free run stays within 0.4 std of the record (forecast skill, no truth)."""
        U = self.U(Y); v = []
        for a in np.linspace(0, len(U) - warm - ahead - 1, nseg).astype(int):
            r = np.zeros(N)
            for t in range(a, a + warm): r = self.step(r, U[t])
            P, _ = self.free(r, ahead); e = np.linalg.norm(P / self.sd[:self.d] - U[a + warm:a + warm + ahead, :self.d], axis=1) / np.sqrt(self.d)
            v.append(np.argmax(e > .4) if (e > .4).any() else ahead)
        return float(np.median(v))

    def driven_states(self, Y, at):
        """Reservoir state after being driven by the true record up to sample s - 1, for each s in at (sorted)."""
        U = self.U(Y); r = np.zeros(N); out = {}; want = set(int(s) for s in at)
        for t in range(len(U)):
            r = self.step(r, U[t])
            if t + self.lag + 1 in want: out[t + self.lag + 1] = r.copy()
        return out

    def fixed_points(self, Y, dt, n=12, keep=3):
        """Exact fixed points of the closed-loop map (Newton from n data states), eigenvalues of its Jacobian there:
        the keep with the largest |mu| (slowest), lambda = log(mu) / dt. As kobayashi.py, with fewer starts."""
        M = self.A.toarray() + self.Win @ self.W; out = []
        for y in Y[np.random.default_rng(0).choice(len(Y), n)]:
            r = np.zeros(N); u = np.r_[y, y] / self.sd
            for _ in range(600): r = self.step(r, u)
            for _ in range(25):
                th = np.tanh(M @ r); F = th - r
                dr = np.linalg.solve((1 - th**2)[:, None] * M - np.eye(N), -F); nrm = np.linalg.norm(dr)
                r = r + dr * min(1, 5 / (nrm + 1e-12))
                if nrm < 1e-9: break
            else: continue
            x = (self.W @ r)[:self.d] * self.sd[:self.d]
            if np.abs(x / self.sd[:self.d]).max() > 8 or any(np.linalg.norm((x - o[0]) / self.sd[:self.d]) < .02 for o in out): continue
            J = (1 - AL) * np.eye(N) + AL * (1 - np.tanh(M @ r)**2)[:, None] * M
            mu = np.linalg.eigvals(J); mu = mu[np.argsort(-abs(mu))][:keep]
            out.append((x, 1, np.log(mu.astype(complex)) / dt))
        return out


def fit(Y, lag, seed=0, tn=TN):
    """Train at every sig on the first 80 %, keep the one with the longest forecast on the last 20 %."""
    n = int(.8 * len(Y)); sd = Y[:n].std(0); best = None
    for sig in SIGS:
        R = Reservoir(sig, lag, sd, seed).train(Y[:n], tn=tn, seed=seed); v = R.valid_time(Y[n:])
        if best is None or v > best[0]: best = (v, sig, R)
    return best
