"""Data and plots for lqn_step_by_step.ipynb. The method itself is in the notebook, not here."""
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
from scipy.signal import savgol_filter

BLUE, HOT, GREY = '#2a5bd7', '#d1495b', '#8a8a94'
plt.rcParams.update({'figure.dpi': 110, 'axes.spines.top': False, 'axes.spines.right': False, 'font.size': 11})


def simulate(f, start, T, h):
    return solve_ivp(lambda t, s: f(s), (0, T), start, t_eval=np.arange(0, T, h), rtol=1e-9, atol=1e-9).y.T


def brusselator(p):
    x, y = p
    return np.array([1 + x**2 * y - 4 * x, 3 * x - x**2 * y])


def brusselator_data():
    """Six short runs from different starts. Velocities come straight from the equations: no noise, no smoothing."""
    X = np.vstack([simulate(brusselator, s, 7, 0.1) for s in
                   [(1.35, 2.9), (0.7, 3.3), (1.2, 3.5), (0.6, 2.6), (1.7, 2.2), (1.0, 2.3)]])
    return X, brusselator(X.T).T


ROSSLER_POINT = np.array([0.00703, -0.03513, 0.03513])
ROSSLER_EIG = np.array([0.0970 + 0.9952j, 0.0970 - 0.9952j, -5.687])
H = 0.06                                                    # sample spacing: about 100 samples per loop


def rossler_signal(loops=300):
    f = lambda s: np.array([-s[1] - s[2], s[0] + 0.2 * s[1], 0.2 + s[2] * (s[0] - 5.7)])
    return simulate(f, (1, 1, 0), (loops + 20) * 100 * H, H)[2000:]


LORENZ_POINT = np.array([72**0.5, 72**0.5, 27.0])
LORENZ_EIG = np.linalg.eigvals(np.array([[-10, 10, 0], [1, -1, -72**0.5], [72**0.5, 72**0.5, -8 / 3]]))


def lorenz_data():
    """Clean Lorenz record with exact velocities."""
    f = lambda s: np.array([10 * (s[1] - s[0]), s[0] * (28 - s[2]) - s[1], s[0] * s[1] - 8 / 3 * s[2]])
    X = simulate(f, (1, 1, 20), 300, 0.01)[2000:]
    return X, f(X.T).T


def add_noise(Y, level, rng):
    return Y + level * Y.std(0) * rng.standard_normal(Y.shape)


def smooth(Y, window):
    """Slide a cubic over the signal: position and velocity are its value and slope at the middle."""
    return savgol_filter(Y, window, 3, axis=0), savgol_filter(Y, window, 3, deriv=1, delta=H, axis=0)


def _field(ax):
    g = np.stack(np.meshgrid(np.linspace(0.3, 2.1, 17), np.linspace(1.5, 4.3, 15)))
    v = brusselator(g); s = np.hypot(*v)
    ax.quiver(*g, *(v / s * s**0.35), color=GREY, alpha=0.6, width=0.003)
    ax.set(xlim=(0.2, 2.2), ylim=(1.4, 4.4), xlabel='x', ylabel='y')


def plot_neighbors(X, c, idx):
    fig, ax = plt.subplots(figsize=(6.5, 5)); _field(ax)
    ax.plot(*X.T, '.', color='k', ms=3, alpha=0.5, label='data')
    ax.plot(*X[idx].T, 'o', color=BLUE, ms=6, label=f'{len(idx)} neighbors')
    ax.plot(*c, 'o', color=HOT, ms=10, label='guess'); ax.plot(1, 3, 'k+', ms=14, mew=2.5, label='true point')
    ax.legend(loc='upper right', framealpha=1); plt.show()


def plot_step(c, a, J, Q, step):
    """Where each fitted velocity component is zero: linear part (solid) and full quadratic (dotted)."""
    fig, ax = plt.subplots(figsize=(6.5, 5))
    x, y = np.meshgrid(np.linspace(0.4, 1.8, 200), np.linspace(1.9, 4.1, 200)); u = np.stack([x - c[0], y - c[1]])
    for i, col in enumerate((BLUE, 'k')):
        line = a[i] + J[i, 0] * u[0] + J[i, 1] * u[1]
        ax.contour(x, y, line, [0], colors=[col], linewidths=2.5)
        ax.contour(x, y, line + Q[i, 0] * u[0]**2 + Q[i, 1] * u[0] * u[1] + Q[i, 2] * u[1]**2, [0], colors=[col], linestyles='dotted')
        ax.plot([], [], color=col, lw=2.5, label=f'velocity {i + 1} = 0')
    ax.plot(*c, 'o', color=HOT, ms=10, label='guess'); ax.plot(*(c + step), 'o', mfc='none', mec=HOT, mew=2.5, ms=15, label='next guess')
    ax.plot(1, 3, 'k+', ms=14, mew=2.5, label='true point'); ax.set(xlabel='x', ylabel='y'); ax.legend(); plt.show()


def plot_convergence(runs, tol):
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    for (name, r), col in zip(runs.items(), (BLUE, HOT)):
        ax.semilogy(range(1, len(r['steps']) + 1), r['steps'], 'o-', color=col, label=name)
    ax.axhline(tol, color='k', ls='--', lw=1); ax.text(1.01, tol, 'stop here', transform=ax.get_yaxis_transform(), va='center')
    ax.set(xlabel='round', ylabel='size of the step (std)'); ax.legend(loc='center right'); plt.show()


def plot_landings(X, landings):
    fig, ax = plt.subplots(figsize=(6.5, 5.5)); ax.plot(*X.T, '.', color='k', ms=3, alpha=0.5, label='data')
    P = np.array([p for p in landings if p is not None])
    ax.plot(*P.T, 'o', mfc='none', mec=HOT, mew=2, ms=12, label='where the search settled'); ax.plot(1, 3, 'k+', ms=14, mew=2.5, label='true point')
    ax.set(xlabel='x', ylabel='y'); ax.legend(); plt.show()


def plot_sweep(x, rows, xlabel, title, logx=False):
    """rows: (middle, low, high) of the fast eigenvalue for each x."""
    m, lo, hi = np.array(rows).T; fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.axhline(ROSSLER_EIG[2].real, color='k', lw=1.5); ax.text(1.01, ROSSLER_EIG[2].real, 'true value', transform=ax.get_yaxis_transform(), va='center')
    ax.errorbar(x, m, [m - lo, hi - m], fmt='o-', color=HOT, capsize=5, lw=1.5)
    if logx: ax.set_xscale('log')
    ax.set_xticks(x, [str(v) for v in x]); ax.minorticks_off()
    ax.set(xlabel=xlabel, ylabel='fast eigenvalue', title=title); plt.show()


def plot_clouds(clouds):
    """Estimates from many noise draws in the complex plane: the slow pair and the fast value on separate axes."""
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 4)); cols = [BLUE, HOT]
    for (name, E), col in zip(clouds.items(), cols):
        for e in E:
            fast = e[np.argmin(e.real)]; slow = [v for v in e if v is not fast and v != fast]
            ax[0].plot([v.real for v in slow], [abs(v.imag) for v in slow], 'o', color=col, alpha=0.5); ax[1].plot(fast.real, fast.imag, 'o', color=col, alpha=0.5)
        ax[1].plot([], [], 'o', color=col, label=name)
    ax[0].plot(0.0970, 0.9952, 'k+', ms=16, mew=2.5); ax[1].plot(-5.687, 0, 'k+', ms=16, mew=2.5, label='true')
    ax[0].axvline(0, color=GREY, lw=1); ax[0].set(title='Slow spiral pair', xlabel='growth rate', ylabel='frequency')
    ax[1].set(title='Fast eigenvalue', xlabel='real part', ylabel='imaginary part', ylim=(-1, 1)); ax[1].legend(); plt.tight_layout(); plt.show()
