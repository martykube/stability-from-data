"""Shared loading, intervals and style for the paper figures. See SCHEMA.md."""
import os, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'bench'))
from scoring import share  # noqa: E402  the one interval rule: resample whole systems, 90 %

# Validated reference palette (dataviz skill, light surface). Noise is magnitude -> one hue, light to dark.
BLUE_SEQ = {0.0: '#6aabf1', 0.01: '#2370cd', 0.03: '#0e3d7e'}
CAT = ['#257de0', '#f47230', '#00b894']          # at most three series per panel
INK, INK2, GRID, BAND = '#191919', '#666666', '#e6e6e6', '#d9d9d9'
SET_LABEL = {'development': 'Development', 'held_out': 'Held out', 'fresh_params': 'New parameters'}
METHOD_LABEL = {'affine': 'Affine local fit', 'lqn': 'LQN', 'so': 'So transform', 'upo': 'TISEAN upo', 'cubic': 'Global cubic',
                'kobayashi': 'Reservoir (Kobayashi)', 'rknet': 'RK network', 'dynamix': 'DynaMix'}

plt.rcParams.update({'font.size': 9, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2,
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': GRID,
                     'grid.linewidth': 0.6, 'axes.axisbelow': True, 'lines.linewidth': 2, 'savefig.dpi': 200,
                     'savefig.bbox': 'tight', 'legend.frameon': False})


def data_dir():
    """figures/data unless --fake is given (or SFD_FIG_DATA points elsewhere)."""
    if '--fake' in sys.argv: return os.path.join(HERE, 'fake')
    return os.environ.get('SFD_FIG_DATA', os.path.join(HERE, 'data'))


def load(name):
    return pd.read_csv(os.path.join(data_dir(), name))


def is_fake():
    return os.path.exists(os.path.join(data_dir(), 'FAKE'))


def label(r):
    m = METHOD_LABEL.get(r['method'], r['method'])
    return m if r.get('readout', '-') in ('-', '', None) or pd.isna(r.get('readout')) else f"{m} ({r['readout'].replace('_', ' ')})"


def add_label(d):
    d = d.copy(); d['label'] = [label(r) for _, r in d.iterrows()]; return d


def save(fig, name):
    if is_fake():
        fig.text(0.5, 0.5, 'FAKE DATA', ha='center', va='center', fontsize=48, color='#ec4647', alpha=0.25, rotation=20,
                 transform=fig.transFigure, zorder=100)
    out = os.path.join(HERE, 'out' + ('-fake' if is_fake() else ''), name)
    os.makedirs(os.path.dirname(out), exist_ok=True); fig.savefig(out); plt.close(fig); print('wrote', os.path.relpath(out, ROOT))


def good(d):
    """The headline test: found, and every eigenvalue within 10 %."""
    return d.found.astype(bool) & (d.worst < 0.1)
