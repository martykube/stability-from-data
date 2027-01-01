"""What does scan.py say about records that are NOT aperiodic? Three channels, 20,000 samples, dt 0.05."""
import os, warnings
os.environ['OMP_NUM_THREADS'] = '4'
import numpy as np; from scipy.integrate import solve_ivp; from scan import scan
warnings.filterwarnings('ignore'); rng = np.random.default_rng(0); n, dt = 20000, .05; t = np.arange(n) * dt
def vdp(t, u): return [u[1], (1 - u[0]**2) * u[1] - u[0], u[0] - u[2]]     # limit cycle round an unstable focus at 0, eig 0.5+-0.866i, -1
P = solve_ivp(vdp, (0, t[-1] + 50), [1, 0, 0], t_eval=t + 50, rtol=1e-9, atol=1e-10).y.T
A = np.array([[-.1, 1, 0], [-1, -.1, 0], [0, 0, -.5]]); S = np.zeros((n, 3)); E = np.eye(3) + dt * A + dt**2 / 2 * A @ A
for i in range(1, n): S[i] = E @ S[i-1] + .05 * np.sqrt(dt) * rng.standard_normal(3)
cases = {'periodic, no noise (true: focus at 0, 0.5+-0.866i, -1)': P, 'periodic, 1% noise': P + .01 * P.std(0) * rng.standard_normal(P.shape),
 'steady, sensor noise only': 1 + .01 * rng.standard_normal((n, 3)), 'steady, kicked by random forcing (true: at 0, -0.1+-1i, -0.5)': S,
 'linear trend + noise': np.c_[t, 2 * t, -t] / 1000 + .01 * rng.standard_normal((n, 3))}
for k, Y in cases.items():
    try: Q = scan(Y, dt); R = Q['candidates']
    except Exception as e: print(f'\n{k}: ERROR {e!r}'); continue
    print(f'\n{k}: label {Q["case"]!r} ' + ', '.join(f'{a} {b:.3g}' for a, b in Q['case_measures'].items()) + f'; {len(R)} candidates, grades ' + str({g: sum(r["grade"] == g for r in R) for g in 'ABC'}))
    for r in R[:2]: print('  ', r['grade'], np.round(r['x'], 3), f"support {r['support']}/{r['starts']}", r['kind'], 'rates', r['rates'], [f'{a:.2f}{b:+.2f}i' for a, b in r['eig']])
