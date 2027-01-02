"""Builds readouts_explained.ipynb (cells only; run it with nbconvert --execute). Edit here, not in the notebook.
Explains three readouts of the pretrained models (short-forecast pieces, Panda's long forecast, restarts; frozen
in bench/METHODS.md rows 12 to 15) with pictures from the forecast caches. The caches are not in git (results/*_cache); without them the
notebook prints the summary tables only, so it still runs in CI."""
import os
import nbformat as nbf
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
C = []
C.append(md(r"""# How the pretrained models are asked for data: three readouts

Three readouts in `bench/METHODS.md` (section 2, rows 12 to 15) are about **how** DynaMix and Panda are asked for data, not about their settings. This notebook shows what each readout does, on one system first and then on all 55 development systems; the choices it led to are in section 4.

The thread through all three: LQN fits the velocity $\dot y \approx J (y - y^*)$ in a small patch around a fixed point $y^*$. **Near a fixed point the true velocity goes to zero**, so a forecast that is excellent step by step can still be useless there: a small absolute error is a large error relative to a velocity that is almost zero.

1. Short forecasts in pieces
2. Panda's 300-turn forecast
3. Restarts near the candidates
4. The choices made

Example system: **Chen** (Lorenz-like, three fixed points), noise 0 %. Records as everywhere: 100 samples per period, 400 periods, seed 3, stride 4 (25 samples a turn)."""))
C.append(md(r"""**In short.**
- Near a fixed point the true velocity goes to zero, so a forecast that is excellent step by step is still poor exactly where LQN looks: a small error is large next to an almost-zero velocity.
- Cutting the true record into pieces costs nothing (53 % against 51 %), so the readout is sound; the models' pieces score 7-13 %.
- Panda's 300-turn forecast settles to a near-constant that is not a fixed point (0 %).
- Restarts near the candidates help a little on the true record (56 / 49 %), match it for the reservoir, and leave DynaMix and Panda near 9 %."""))
C.append(code(r"""import os, sys, glob
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.join('..', 'bench'))
from scoring import share
R = os.path.join('..', 'results'); EX = 'Chen'
SC, PC, RC = (os.path.join(R, d) for d in ('short_cache', 'panda_cache', 'restart_cache'))
HAVE = all(os.path.exists(os.path.join(d, f'{EX}_0.0.npz')) for d in (SC, PC, RC))
print('forecast caches present' if HAVE else 'forecast caches NOT present: tables only (the pictures need results/*_cache from beelink)')
def table(d, by):
    d = d.copy(); d['good'] = d.found & (d.worst < .1); rows = []
    for k, q in d.groupby(by, sort=False):
        a, lo, hi = share(q.good, q.system); k = k if isinstance(k, tuple) else (k,)
        rows.append(dict(zip(by, k), found=q.found.mean(), within10=a, lo=lo, hi=hi, median_worst=q.worst.median()))
    return pd.DataFrame(rows)
fmt = lambda x: f'{x:.2f}'
def near(Y, ty, sd):
    # distance (in std) from each sample to the nearest true fixed point
    return np.min(np.linalg.norm((Y[:, None, :] - ty[None]) / sd, axis=2), axis=1)
def vel(P, dt):
    # velocity inside each piece (central differences along the piece)
    return np.gradient(P, dt, axis=1)"""))

C.append(md(r"""## 1. Short forecasts in pieces

Instead of one long forecast, the model is started at every piece boundary with the true history as context and asked for the next `h` samples only (10 samples = 0.4 turn, 25 = 1 turn). LQN then reads the stitched pieces, with derivatives taken inside each piece only. The control is the true record cut into the same pieces.

**1a. What the pieces look like.** Two turns of Chen's first coordinate: truth in grey, each forecast piece in colour starting where it was asked."""))
C.append(code(r"""if HAVE:
    r = np.load(os.path.join(SC, f'{EX}_0.0.npz')); Y, dt = r['Y'], float(r['dt']); ref = Y[2000:]
    fig, axs = plt.subplots(2, 1, figsize=(11, 5), sharex=True)
    for ax, (m, h) in zip(axs, (('dynamix', 25), ('panda', 10))):
        P = np.load(os.path.join(SC, f'{EX}_0.0.{m}.h{h}.npy')); a, b = 1000, 1100
        ax.plot(np.arange(a, b), ref[a:b, 0], color='0.6', lw=3, label='truth')
        for i in range(a // h, b // h):
            ax.plot(np.arange(i * h, i * h + h), P[i, :, 0], lw=1.2, color='C1' if m == 'dynamix' else 'C2')
        ax.set_title(f'{m}: pieces of {h} samples'); ax.set_ylabel('x')
    axs[1].set_xlabel('sample (25 a turn)'); plt.tight_layout(); plt.show()"""))
C.append(md(r"""Step by step the pieces sit almost on the truth. **1b. Error inside a piece**, median over all 55 systems (noise 0), in units of the record's standard deviation, against the typical distance the state moves in one sample."""))
C.append(code(r"""if HAVE:
    E = {}; step = []
    for f in sorted(glob.glob(os.path.join(SC, '*_0.0.npz'))):
        r = np.load(f); ref = r['Y'][2000:]; sd = r['sd']; step.append(np.median(np.linalg.norm(np.diff(ref, axis=0) / sd, axis=1)))
        for m, h in (('dynamix', 25), ('dynamix', 10), ('panda', 25), ('panda', 10)):
            fp = f.replace('.npz', f'.{m}.h{h}.npy')
            if not os.path.exists(fp): continue
            P = np.load(fp); T = ref[:len(P) * h].reshape(len(P), h, -1)
            E.setdefault((m, h), []).append(np.median(np.linalg.norm((P - T) / sd, axis=2), axis=0))
    plt.figure(figsize=(7, 3.5))
    for (m, h), v in E.items(): plt.plot(np.arange(1, h + 1), np.median(v, axis=0), 'o-' if h == 10 else '-', ms=3, label=f'{m}, h {h}', color='C1' if m == 'dynamix' else 'C2', alpha=1 if h == 25 else .6)
    plt.axhline(np.median(step), color='k', ls=':', label='one sample of motion'); plt.yscale('log')
    plt.xlabel('step inside the piece'); plt.ylabel('error (std)'); plt.legend(fontsize=8); plt.tight_layout(); plt.show()"""))
C.append(md(r"""**1c. Why that is not enough near a fixed point.** The same pieces, but now the error in the **velocity** relative to the true velocity, binned by how far the piece is from the nearest true fixed point. LQN only uses data in the patch, a few tenths of a std from the point."""))
C.append(code(r"""if HAVE:
    bins = np.array([0, .1, .2, .4, .8, 1.6, 5]); out = {}
    for f in sorted(glob.glob(os.path.join(SC, '*_0.0.npz'))):
        r = np.load(f); ref = r['Y'][2000:]; sd = r['sd']; dt = float(r['dt']); ty = r['ty']
        for m, h in (('dynamix', 25), ('panda', 10)):
            fp = f.replace('.npz', f'.{m}.h{h}.npy')
            if not os.path.exists(fp): continue
            P = np.load(fp); T = ref[:len(P) * h].reshape(len(P), h, -1)
            vt, vp = vel(T, dt)[:, 1:-1], vel(P, dt)[:, 1:-1]
            rel = (np.linalg.norm((vp - vt) / sd, axis=2) / np.linalg.norm(vt / sd, axis=2)).ravel()
            dist = near(T[:, 1:-1].reshape(-1, T.shape[2]), ty, sd)
            out.setdefault(m, []).append(pd.DataFrame(dict(d=dist, rel=rel)))
    plt.figure(figsize=(7, 3.5))
    for m, v in out.items():
        q = pd.concat(v); q['bin'] = pd.cut(q.d, bins); g = q.groupby('bin', observed=True).rel.median()
        plt.plot([b.mid for b in g.index], g.values * 100, 'o-', label=m, color='C1' if m == 'dynamix' else 'C2')
    plt.axhline(10, color='k', ls=':', label='10 %'); plt.xscale('log'); plt.yscale('log')
    plt.xlabel('distance to the nearest true fixed point (std)'); plt.ylabel('velocity error / true velocity (%)'); plt.legend(); plt.tight_layout(); plt.show()"""))
C.append(md(r"""This explains the short-forecast result: far from the fixed points the velocity error is small, and inside the patch it grows past the size of the velocity itself. **The scores** (all eigenvalues within 10 %):"""))
C.append(code(r"""print(table(pd.read_csv(os.path.join(R, 'short_forecast_check.csv')), ['noise', 'source', 'h']).to_string(index=False, float_format=fmt))"""))
C.append(md(r"""Cutting the true record into pieces costs nothing (53 % against 51 % uncut), so the readout itself is sound; the models' pieces score 7-13 %. The piece length barely matters: DynaMix 13 % at 25 samples and 9 % at 10, Panda 9 % at 10 and 7 % at 25, with overlapping ranges."""))

C.append(md(r"""## 2. Panda's 300-turn forecast

Panda is given 512 points of context and asked for 7500 points (300 turns), the same length as the record; LQN then reads the forecast as if it were a measured record. **2a. What the forecast does**, Chen and three more systems:"""))
C.append(code(r"""if HAVE:
    names = [EX, 'Rucklidge', 'GenesioTesi', 'SprottJ']
    fig, axs = plt.subplots(len(names), 1, figsize=(11, 7), sharex=True)
    for ax, n in zip(axs, names):
        f = os.path.join(PC, f'{n}_0.0.npz')
        if not os.path.exists(f): continue
        r = np.load(f); P = np.load(f.replace('.npz', '.panda.npy'))
        ax.plot(r['ref'][:, 0], color='0.6', lw=.6, label='truth'); ax.plot(P[:, 0], color='C2', lw=.6, label='Panda')
        for y in r['ty'][:, 0]: ax.axhline(y, color='k', ls=':', lw=.8)
        ax.set_ylabel(n, fontsize=8)
    axs[0].legend(loc='upper right', fontsize=8); axs[-1].set_xlabel('sample (25 a turn); dotted: true fixed points, first coordinate')
    plt.tight_layout(); plt.show()"""))
C.append(md(r"""**2b. How fast it dies out**, all systems: the spread of the forecast over a sliding window of 4 turns, relative to the true record's, median and middle half."""))
C.append(code(r"""if HAVE:
    S = []; gap = []
    for f in sorted(glob.glob(os.path.join(PC, '*_0.0.npz'))):
        r = np.load(f); P = np.load(f.replace('.npz', '.panda.npy'))
        if not np.isfinite(P).all(): continue
        w = 100; s = np.array([np.linalg.norm(P[i:i + w].std(0) / r['sd']) for i in range(0, len(P) - w, w)]) / np.sqrt(3)
        S.append(s); gap.append(near(P[-w:].mean(0)[None], r['ty'], r['sd'])[0])
    S = np.array(S); x = np.arange(S.shape[1]) * 4
    plt.figure(figsize=(7, 3.3)); plt.plot(x, np.median(S, 0), color='C2'); plt.fill_between(x, *np.percentile(S, [25, 75], 0), color='C2', alpha=.25)
    plt.axhline(1, color='0.6', ls=':', label='truth'); plt.xlabel('turns into the forecast'); plt.ylabel('spread / true spread'); plt.legend(); plt.tight_layout(); plt.show()
    gap = np.array(gap); print(f'where the forecast ends up: median {np.median(gap):.2f} std from the nearest true fixed point; within 0.2 std on {(gap < .2).mean():.0%} of systems')"""))
C.append(code(r"""print(table(pd.read_csv(os.path.join(R, 'panda_trajectory_check.csv')), ['noise', 'source']).to_string(index=False, float_format=fmt))"""))
C.append(md(r"""Panda's long forecast mostly settles to a near-constant that is **not** a true fixed point, so LQN has nothing to read (0 %). There are two fair readings, which is why a decision was needed: (a) it is a real finding about what the model's dynamics carry, at a horizon far beyond what Panda was built and evaluated for; (b) it is an unfair use of a short-horizon forecaster, already covered by the short-forecast and restart readouts that ask Panda only for what it is built to do."""))

C.append(md(r"""## 3. Restarts near the candidates

The short-forecast readout spends most of its pieces far from the fixed points, where LQN does not look. Restarts aim the model at the patch instead: for each candidate the patch detector finds in the true record, take up to 60 passes that come closest to it (at least one turn apart), start the model 12 samples before the closest approach with the true history as context, and keep 25 samples. LQN reads only those pieces. "True restarts" are the same pieces cut from the true record: the ceiling for the idea.

**3a. Where the restart pieces are**, Chen, first two coordinates: the true record in grey, true fixed points as black circles, candidates as red crosses, and the pieces from the truth, DynaMix, Panda and the reservoir."""))
C.append(code(r"""if HAVE:
    r = np.load(os.path.join(RC, f'{EX}_0.0.npz')); ref = r['Y'][2000:]; S = r['starts']
    fig, axs = plt.subplots(1, 4, figsize=(13, 3.4), sharex=True, sharey=True)
    for ax, (src, col) in zip(axs, (('true', 'C0'), ('dynamix', 'C1'), ('panda', 'C2'), ('reservoir', 'C3'))):
        ax.plot(ref[::2, 0], ref[::2, 1], color='0.85', lw=.3)
        P = np.stack([ref[s:s + 25] for s in S]) if src == 'true' else np.load(os.path.join(RC, f'{EX}_0.0.{src}.npy'))
        for p in P[::3]: ax.plot(p[:, 0], p[:, 1], color=col, lw=.7)
        ax.plot(r['ty'][:, 0], r['ty'][:, 1], 'ko', mfc='none', ms=8); ax.plot(r['cand'][:, 0], r['cand'][:, 1], 'rx', ms=8)
        ax.set_title(src)
    plt.tight_layout(); plt.show()"""))
C.append(md(r"""**3b. How much closer the restart data is**: the share of samples within 0.2 and 0.4 std of a true fixed point, in the whole record and in the restart pieces, all systems. (Chen in 3a shows why it is not more: a piece is one full turn, and near a spiral fixed point a turn goes around the point rather than staying at it.)"""))
C.append(code(r"""if HAVE:
    a, b, a2, b2 = [], [], [], []
    for f in sorted(glob.glob(os.path.join(RC, '*_0.0.npz'))):
        r = np.load(f); ref = r['Y'][2000:]; S = r['starts']
        if not len(S): continue
        dw, dp = near(ref, r['ty'], r['sd']), near(np.concatenate([ref[s:s + 25] for s in S]), r['ty'], r['sd'])
        a.append((dw < .4).mean()); b.append((dp < .4).mean()); a2.append((dw < .2).mean()); b2.append((dp < .2).mean())
    print(f'within 0.2 std of a true fixed point: whole record median {np.median(a2):.1%}, restart pieces median {np.median(b2):.1%}')
    print(f'within 0.4 std of a true fixed point: whole record median {np.median(a):.1%}, restart pieces median {np.median(b):.1%}')"""))
C.append(code(r"""print(table(pd.read_csv(os.path.join(R, 'restart_check.csv')), ['noise', 'source']).to_string(index=False, float_format=fmt))"""))
C.append(md(r"""Restarts help a little, not a lot: the true restarts beat the whole record by about 5 points (56 / 49 % against 51 / 45 %, ranges overlapping), because the pieces are only somewhat closer to the fixed points (3b). The reservoir with the frozen recipe (1 % training noise) matches the true record (51 / 50 %; without training noise it was 36 / 51 %, `results/restart_check_tn0.csv`). DynaMix and Panda stay near 9 %: aiming them at the patch does not help, because the patch is exactly where their velocities are worst (1c)."""))

C.append(md(r"""## 4. The choices made

| # | Decision | Options | Chosen (2026-12-29) |
|---|---|---|---|
| 1 | Short-forecast piece length | (a) each model's best on development: DynaMix 25, Panda 10; (b) one length for both (25: one turn); (c) report both lengths | (a); (b) is as defensible, the scores barely move |
| 2 | Panda's 300-turn forecast | (a) freeze and report, with the horizon caveat; (b) drop it, the short pieces and restarts already ask Panda for what it is built for | (a): it is the same test DynaMix gets, and the caveat is one sentence |
| 3 | Restart readout | (a) freeze as run (60 passes, start 12 samples early, keep 25), report for truth, DynaMix, Panda, reservoir; (b) drop it | (a): it is the cleanest test of "the model supplies data near the fixed point", and the true-restart ceiling makes it fair |

All three are frozen in `bench/METHODS.md` (rows 12 to 15), before the held-out systems, the boards and the wild data are opened."""))
nb = nbf.v4.new_notebook(cells=C, metadata={'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}})
nbf.write(nb, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'readouts_explained.ipynb'))
