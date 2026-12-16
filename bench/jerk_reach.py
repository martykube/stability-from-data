"""Are the periodic jerk settings invisible in principle, or cut by our own 'within 1 std of data' rule in Local.iterate?"""
import numpy as np, warnings
from scipy.integrate import solve_ivp
from estimators.local import Local
from scan import match
warnings.filterwarnings('ignore'); DT = 2e-4 / 4.7e-3
class NoCut(Local):
    def iterate(self, c0, iters=30, tol=1e-6):
        c = np.asarray(c0, float)
        for _ in range(iters):
            A, b = self.fit_affine(c)
            try: cn = np.linalg.solve(A, -b)
            except np.linalg.LinAlgError: return None
            if not np.isfinite(cn).all() or np.linalg.norm(cn / self.s) > 50: return None
            st = np.linalg.norm((cn - c) / self.s); c = cn
            if st < tol: break
        return (c, np.linalg.eigvals(A)) if st < 1e-3 else None
for A in (.605, .625, .7, .833):
    t = np.arange(44000) * DT; Y = solve_ivp(lambda t, u: [u[1], u[2], -A*u[2] - u[1] + abs(u[0]) - 1], (0, t[-1]), [.1, 0, 0], t_eval=t, rtol=1e-9, atol=1e-10, max_step=.05).y.T[4000:]; sd = Y.std(0)
    pk = Y[1:-1, 0][(Y[1:-1, 0] > Y[:-2, 0]) & (Y[1:-1, 0] > Y[2:, 0])]
    for z in (0., .003, .01):
        Yn = Y + z * sd * np.random.default_rng(0).standard_normal(Y.shape); o = []
        for fp in (-1., 1.):
            x = np.array([fp, 0, 0]); ev = np.linalg.eigvals(np.array([[0, 1, 0], [0, 0, 1], [np.sign(fp), -1, -A]])).astype(complex)
            e = NoCut(t[:40000], Yn, k=120, weight='gauss', fit='ols', deriv='sg', spp=136); S = [q for q in e.find_all(40) if q[2] >= 3 and np.linalg.norm((q[0] - x) / sd) < .2]
            o.append(f'x*={fp:+.0f} nearest {e.tree.query(x / sd)[0]:.2f}: ' + (f'found by {S[0][2]}/40, worst eig err {max(abs(match(ev, S[0][1].astype(complex)) - ev) / abs(ev)):.3f}' if S else 'not found'))
        print(f'A {A} distinct peaks {len(np.unique(pk.round(2)))} noise {z}: ' + ' | '.join(o), flush=True)
