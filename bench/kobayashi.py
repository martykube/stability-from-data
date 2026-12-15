"""Reproduce Kobayashi et al. 2021 (PRE 104, 044215) on Lorenz r=28, plus the control the paper lacks.
STATED in the paper: N=2000, dt=0.01, rho=0.99, alpha=0.3, beta=0.002, delay 0.11, training length T=5000,
input = output = (x,y,z) now and one delay back; eigenvalues from a cubic regression on the MODEL trajectory.
NOT stated, chosen here: A sparse uniform (20 per row); W_in uniform[-sig,sig] on inputs divided by their std
(not centred); sig picked by free-run forecast time on held-out data (never by the truth).
Three routes are scored against the truth:
  model-cubic  : cubic regression on the reservoir's free-run trajectory (their route)
  model-exact  : Newton on the closed-loop reservoir map itself, leading eigenvalues of its Jacobian
  data-cubic   : the SAME cubic regression applied directly to the training data (control)
  data-LQN     : our local quadratic Newton on the same training data"""
import sys, os, json, time, itertools, warnings
import numpy as np, scipy.sparse as sp, scipy.linalg as sl
from scipy.optimize import fsolve, linear_sum_assignment
warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from estimators.local import Local
DT, N, RHO, AL, BETA, LAG = 0.01, 2000, 0.99, 0.3, 0.002, 11
SG, RR, BB = 10., 28., 8 / 3


def lorenz(n, seed):
    f = lambda x, y, z: (SG * (y - x), RR * x - y - x * z, x * y - BB * z)
    x, y, z = np.random.default_rng(seed).normal(0, 5, 3) + (0, 0, 25); h = DT / 2; out = np.empty((n, 3))
    for i in range(-5000, n):
        if i >= 0: out[i] = x, y, z
        for _ in range(2):
            a = f(x, y, z); b = f(x + h/2*a[0], y + h/2*a[1], z + h/2*a[2])
            c = f(x + h/2*b[0], y + h/2*b[1], z + h/2*b[2]); d = f(x + h*c[0], y + h*c[1], z + h*c[2])
            x += h/6*(a[0]+2*b[0]+2*c[0]+d[0]); y += h/6*(a[1]+2*b[1]+2*c[1]+d[1]); z += h/6*(a[2]+2*b[2]+2*c[2]+d[2])
    return out

c_ = np.sqrt(BB * (RR - 1))
TRUE = [np.array([0., 0, 0]), np.array([c_, c_, RR - 1]), np.array([-c_, -c_, RR - 1])]
def Jt(p): x, y, z = p; return np.array([[-SG, SG, 0], [RR - z, -1, -x], [y, x, -BB]])
TEIG = [np.linalg.eigvals(Jt(p)) for p in TRUE]

EXP = [e for e in itertools.product(range(4), repeat=3) if sum(e) <= 3]
def phi(X): return np.stack([X[:, 0]**a * X[:, 1]**b * X[:, 2]**c for a, b, c in EXP], 1)
def cubic(Y):
    """6th-order central differences -> global cubic regression -> roots near the data, eigenvalues."""
    s = Y.std(0); D = sum(w * (Y[3 + j:len(Y) - 3 + j] - Y[3 - j:len(Y) - 3 - j]) for j, w in ((1, 45), (2, -9), (3, 1))) / (60 * DT)
    P = phi(Y[3:-3] / s); C = np.linalg.lstsq(P, D / s, rcond=None)[0]
    f = lambda q: (phi(q[None]) @ C)[0]
    def J(q):
        e = 1e-5; return np.stack([(f(q + e*u) - f(q - e*u)) / (2*e) for u in np.eye(3)], 1)
    out = []; starts = np.r_[Y[np.random.default_rng(0).choice(len(Y), 60)] / s, np.zeros((1, 3))]
    for q0 in starts:
        q, _, ok, _ = fsolve(f, q0, full_output=True)
        if ok == 1 and np.abs(q).max() < 8 and not any(np.linalg.norm(q - o[0] / s) < .05 for o in out):
            out.append((q * s, np.linalg.eigvals(J(q))))
    return out

def score(tag, sols, meta, sd, rows, neig=3):
    for name, p, ev in zip(('O', 'C+', 'C-'), TRUE, TEIG):
        r = dict(meta, route=tag, fp=name, n_sol=len(sols))
        if sols:
            x, e = min(sols, key=lambda q: np.linalg.norm((q[0] - p) / sd))[:2]
            r['loc'] = float(np.linalg.norm((x - p) / sd)); e = np.asarray(e, complex)
            t = ev if neig == 3 else ev[ev.real > 0]            # exact route: unstable eigenvalues only
            C = np.abs(t[:, None] - e[None]); i, j = linear_sum_assignment(C)
            r['err'] = [round(float(C[a, b] / abs(t[a])), 5) for a, b in zip(i, j)]
            r['eig'] = [str(np.round(v, 3)) for v in e[j]]; r['x'] = np.round(x, 3).tolist()
        rows.append(r); print(json.dumps(r), flush=True)

class Res:
    def __init__(self, sig, seed, sd):
        g = np.random.default_rng(seed); A = sp.random(N, N, 20 / N, 'csr', random_state=g, data_rvs=lambda k: g.uniform(-1, 1, k))
        self.A = A * (RHO / abs(sp.linalg.eigs(A, k=1, return_eigenvectors=False, ncv=60)[0]))
        self.Win = g.uniform(-sig, sig, (N, 6)); self.sd = np.r_[sd, sd]
    def step(self, r, u): return (1 - AL) * r + AL * np.tanh(self.A @ r + self.Win @ u)
    def U(self, Y): return np.c_[Y[LAG:], Y[:-LAG]] / self.sd
    def train(self, Y, L0=2000, chunk=4000):
        U = self.U(Y); r = np.zeros(N); G = np.zeros((N, N)); K = np.zeros((N, 6)); B = []; V = []
        for t in range(len(U) - 1):
            r = self.step(r, U[t])
            if t >= L0: B.append(r); V.append(U[t + 1])
            if len(B) == chunk or (t == len(U) - 2 and B):
                M = np.array(B); G += M.T @ M; K += M.T @ np.array(V); B, V = [], []
        self.W = sl.solve(G + BETA * np.eye(N), K, assume_a='pos').T; self.r = r
    def free(self, r, n):
        out = np.empty((n, 3)); W = self.W
        for i in range(n):
            u = W @ r; out[i] = u[:3]; r = self.step(r, u)
        return out * self.sd[:3], r
    def valid_time(self, Y, nseg=10):
        U = self.U(Y); v = []
        for a in np.linspace(0, len(U) - 2600, nseg).astype(int):
            r = np.zeros(N)
            for t in range(a, a + 1500): r = self.step(r, U[t])
            P, _ = self.free(r, 1000); e = np.linalg.norm((P / self.sd[:3] - U[a+1500:a+2500, :3]), axis=1) / np.sqrt(3)
            v.append((np.argmax(e > .4) if (e > .4).any() else 1000) * DT)
        return float(np.median(v))
    def fixed_points(self, Y, n=24):
        M = self.A.toarray() + self.Win @ self.W; out = []
        for y in np.r_[Y[np.random.default_rng(0).choice(len(Y), n)], np.zeros((1, 3)) + .01]:
            r = np.zeros(N); u = np.r_[y, y] / self.sd
            for _ in range(600): r = self.step(r, u)
            for _ in range(25):
                th = np.tanh(M @ r); F = th - r
                dr = np.linalg.solve((1 - th**2)[:, None] * M - np.eye(N), -F); nrm = np.linalg.norm(dr)
                r = r + dr * min(1, 5 / (nrm + 1e-12))
                if nrm < 1e-9: break
            else: continue
            x = (self.W @ r)[:3] * self.sd[:3]
            if np.abs(x / self.sd[:3]).max() > 8 or any(np.linalg.norm((x - o[0]) / self.sd[:3]) < .02 for o in out): continue
            J = (1 - AL) * np.eye(N) + AL * (1 - np.tanh(M @ r)**2)[:, None] * M
            mu = np.linalg.eigvals(J); mu = mu[np.argsort(-abs(mu))][:12]
            out.append((x, np.log(mu.astype(complex)) / DT))
        return out

if __name__ == '__main__':
    quick = '--quick' in sys.argv; T = 20000 if quick else 500000
    clean = lorenz(T + 20000, 1); rows = []; t0 = time.time()
    for noise in ([0.] if quick else [0., .01]):
        Y = clean + noise * clean.std(0) * np.random.default_rng(7).standard_normal(clean.shape)
        tr, va = Y[:T], Y[T:]; sd = tr.std(0); meta = dict(noise=noise)
        score('data-cubic', cubic(tr), meta, sd, rows)
        est = Local(np.arange(T) * DT, tr, k=120, weight='gauss', fit='quad', deriv='sg', spp=75)
        score('data-LQN', [q for q in est.find_all() if q[2] >= 3], meta, sd, rows)
        best = {}
        for sig in ((.3,) if quick else (.03, .1, .3, 1.)):
            R = Res(sig, 0, sd); R.train(tr); best[sig] = (R.valid_time(va), R)
            print('sigma', sig, 'noise', noise, 'valid time', best[sig][0], f'{time.time()-t0:.0f}s', flush=True)
        sig = max(best, key=lambda s: best[s][0])
        for seed in ((0,) if quick else (0, 1, 2)):
            if seed: R = Res(sig, seed, sd); R.train(tr); vt = R.valid_time(va)
            else: vt, R = best[sig]
            m = dict(meta, seed=seed, sigma=sig, valid=vt)
            traj, _ = R.free(R.r, 20000 if quick else 200000)
            m['model_std'] = np.round(traj.std(0) / clean.std(0), 3).tolist()
            if np.isfinite(traj).all(): score('model-cubic', cubic(traj), m, sd, rows)
            score('model-exact', R.fixed_points(tr, 6 if quick else 24), m, sd, rows, neig=1)
            print(f'{time.time()-t0:.0f}s', flush=True)
        json.dump(rows, open(os.path.join(H, '..', 'results', 'kobayashi-lorenz' + ('-quick' if quick else '') + '.json'), 'w'), indent=1)
