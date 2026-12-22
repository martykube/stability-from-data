"""Figure for reproductions/so-1996.md: the So et al. (1996) transform on the Ikeda map, one record per noise level,
as in the paper's Fig. 3. Density of transformed points along the diagonal, against 20 surrogates.
Usage: so_ikeda_figure.py [random_matrices] [seed]  ->  reproductions/so-1996-fig3.png"""
import sys, os, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from so_ikeda import ikeda, truth, so, density, aaft

def panel(eps, seed, n_rand):
    rng = np.random.default_rng(seed); x0 = ikeda(1024, rng); rad = np.ptp(x0) / 2
    x = x0 + eps * rad * rng.uniform(-1, 1, 1024); lo, hi = x.min(), x.max(); bins = 100; tube = .02 * rad * 2
    c = (np.arange(bins) + .5) * (hi - lo) / bins + lo
    rho = density(so(x, rng, n_rand=n_rand)[0], lo, hi, bins, tube)
    sur = np.array([density(so(aaft(x, rng), rng, n_rand=n_rand)[0], lo, hi, bins, tube) for _ in range(20)])
    return c, rho, sur

if __name__ == "__main__":
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 300; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    xs = truth()[0]
    fig, axs = plt.subplots(1, 3, figsize=(10, 3.2), sharey=False)
    for ax, eps in zip(axs, (0., .15, .5)):
        c, rho, sur = panel(eps, seed, R)
        ax.fill_between(c, sur.min(0), sur.max(0), color="0.82", lw=0, label="20 surrogates (range)")
        ax.plot(c, rho, color="#1a5fb4", lw=1.4, label="transformed data")
        ax.axvline(xs, color="#c01c28", lw=1, ls="--", label=f"true fixed point ({xs:.3f})")
        ax.set_title(f"noise {eps:.0%} of radius", fontsize=11); ax.set_xlabel("x"); ax.tick_params(labelsize=9)
        for s in ("top", "right"): ax.spines[s].set_visible(False)
    axs[0].set_ylabel("density"); axs[0].legend(fontsize=8, frameon=False, loc="upper left")
    fig.tight_layout(); out = os.path.join(H, "..", "reproductions", "so-1996-fig3.png")
    fig.savefig(out, dpi=150); print("wrote", os.path.normpath(out))
