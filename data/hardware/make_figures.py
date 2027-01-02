"""State diagrams for data/HARDWARE.md: one recording from each board type, with the fitted fixed points marked.

Recordings come from the first clean session at the farm location (2026-12-30), kept in /data/marty/bench-data (not in
git; deposited with the scored recordings). Fixed points are the fitted answer key of the same session: jerk from
chaotic-jerk-circuit `bench/fit_eq.py key` (setting 0, key record rep 0), Lorenz from chaotic-lorenz-circuit
`bench/fit_cal.py` (the opening calibration). Volts are raw ADC volts, as the methods see them.

    .venv/bin/python data/hardware/make_figures.py      -> data/hardware/state-diagrams.png
"""
import hashlib, json, os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BENCH = '/data/marty/bench-data'
HERE = os.path.dirname(os.path.abspath(__file__))
JERK = f'{BENCH}/jerk/board6/20261230-035351-run-sel0-r1.npz'
LORENZ = f'{BENCH}/lorenz/board1/20261230-035347-run-r0.npz'
# fitted fixed points (X, Z) in raw ADC volts, from the keys named above (2026-12-30 session)
JERK_FP = {'x* = +1 (saddle-focus)': (0.9720, -0.0471), 'x* = −1 (saddle-focus)': (-1.0680, -0.0471)}
LORENZ_FP = {'C+': (2.6724, 3.4973), 'C−': (-3.0143, 3.5055), 'O': (-0.1676, -0.1674)}
BLUE, ORANGE, INK, INK2 = '#257de0', '#f47230', '#191919', '#666666'


def volts(path, circuit):
    d = np.load(path); meta = json.loads(str(d['meta'])); c = np.asarray(d['codes'], float)
    if circuit == 'jerk': v = (1.65 - c / 65536 * 3.3) / 0.5                 # jerkproto.codes_to_volts
    else: v = (2.5 * 13 / 23 * 1.2 - c / 65536 * 3.3) / 0.2                  # lorenzproto.codes_to_volts
    fs = meta["fs"]; v = v[int(meta.get("discard_s", 2) * fs):]                # drop the settling time
    return v, fs, hashlib.sha256(open(path, 'rb').read()).hexdigest()[:12]


fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
for ax, (name, path, circ, fp, secs) in zip(axes, [
        ('Jerk board 0006, setting 0', JERK, 'jerk', JERK_FP, 4),
        ('Lorenz board 1', LORENZ, 'lorenz', LORENZ_FP, 4)]):
    v, fs, h = volts(path, circ); n = int(secs * fs)
    ax.plot(v[:n, 0], v[:n, 2], color=BLUE, lw=0.5, alpha=0.8)
    for label, (x, z) in fp.items():
        ax.plot(x, z, 'o', ms=8, color=ORANGE, mec='white', mew=2, zorder=3)
        ax.annotate(label, (x, z), xytext=(8, 8), textcoords='offset points', fontsize=9, color=INK)
    ax.set_title(f'{name}: {secs} s of recording', fontsize=11, color=INK, loc='left')
    ax.set_xlabel('X (V)', color=INK2); ax.set_ylabel('Z (V)', color=INK2)
    ax.text(0.99, 0.01, f'{os.path.basename(path)}  sha256 {h}…', transform=ax.transAxes, ha='right', va='bottom',
            fontsize=7, color=INK2)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    ax.tick_params(colors=INK2); ax.grid(color='#e6e6e6', lw=0.6)
fig.suptitle('The boards, recorded: the attractor in blue, the fitted fixed points in orange (raw ADC volts)',
             fontsize=11, color=INK, x=0.01, ha='left')
plt.tight_layout()
out = os.path.join(HERE, 'state-diagrams.png'); plt.savefig(out, dpi=130, facecolor='white'); print('wrote', out)
