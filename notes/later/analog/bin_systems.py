"""Next paper (Marty, 2026-12-28): which dysts systems can be built as analog boards? Each flow's right-hand side
is read from its source and sorted into bins by the circuit parts it would need:
  polynomial      : sums of products of the state -> integrators + analog multipliers (as the Lorenz board)
  piecewise-linear: |x|, sign, max/min, Heaviside, if -> precision rectifiers / comparators (as the jerk board)
  smooth function : tanh, exp, log, sin/cos, sqrt, non-integer powers, division by the state -> transistor
                    log/antilog cells, differential pairs, dividers, or a function approximation
  forced          : explicit time dependence -> plus an oscillator
  not parsed      : state passed as one array (vector or network systems such as Lorenz96); read by hand
(dysts 1.0 has no delay equations; they were removed after 0.99.)
For polynomial systems the number of distinct product terms (state monomials of degree >= 2) estimates the
multiplier count. Run with the main venv from bench/: python ../notes/later/analog/bin_systems.py"""
import inspect, re, textwrap, sys
import numpy as np, sympy as sp
import dysts.flows as F
from dysts.base import DynSys

PW = r'np\.(abs|sign|heaviside|maximum|minimum|where|floor|ceil|mod|clip|fmod|round)\b|\babs\(|\bif\b|\bmax\(|\bmin\(|%'
SM = r'np\.(tanh|exp|log|log10|sin|cos|tan|arctan|arcsin|arccos|sinh|cosh|sqrt|power|cbrt|exp2)\b|\*\*\s*\(?\s*[0-9]*\.[0-9]|\*\*\s*\(?\s*1\s*/'
rows = []
for name, c in inspect.getmembers(F, inspect.isclass):
    if not issubclass(c, DynSys) or c is DynSys or not c.__module__.startswith('dysts.flows'): continue
    try: src = textwrap.dedent(inspect.getsource(getattr(c._rhs, 'py_func', c._rhs)))
    except Exception: continue
    sig = list(inspect.signature(getattr(c._rhs, 'py_func', c._rhs)).parameters)
    it = sig.index('t') if 't' in sig else None
    if it is None: continue
    states, pars = sig[:it], sig[it + 1:]
    body = src.split(':', 1)[1] if src.lstrip().startswith('def') else src.split('def', 1)[1].split(':', 1)[1]
    delay = 'Delay' in ''.join(b.__name__ for b in c.__mro__)
    forced = bool(re.search(r'\bt\b', body))
    pw, sm = bool(re.search(PW, body)), bool(re.search(SM, body))
    div = False; nprod = None
    if not (pw or sm or delay):
        try:
            X = sp.symbols(states); P = sp.symbols(pars)
            out = getattr(c._rhs, 'py_func', c._rhs)(*X, sp.Symbol('t'), *P)
            monos = set()
            for e in np.atleast_1d(out):
                e = sp.expand(sp.sympify(e))
                if any(s in d.free_symbols for d in [sp.denom(t) for t in sp.Add.make_args(e)] for s in X): div = True
                for t in sp.Add.make_args(e):
                    pd = sp.Poly(t, *X) if not div else None
                    if pd is not None:
                        for m in pd.monoms():
                            if sum(m) >= 2: monos.add(m)
            nprod = len(monos)
        except Exception as ex: nprod = None
    d = len(states)
    kind = 'not parsed' if d == 1 else 'smooth function' if (sm or div) else 'piecewise-linear' if pw else 'polynomial'
    fam = sorted(set(m.group(1) if m.group(1) else 'power/root' for m in re.finditer(SM, body))) if sm else []
    fam = ['division by state'] * div + [{'tanh': 'tanh', 'exp': 'exp/log', 'log': 'exp/log', 'log10': 'exp/log', 'sin': 'trig', 'cos': 'trig', 'tan': 'trig',
           'arctan': 'trig', 'arcsin': 'trig', 'arccos': 'trig', 'sinh': 'exp/log', 'cosh': 'exp/log', 'sqrt': 'power/root', 'power': 'power/root',
           'cbrt': 'power/root', 'exp2': 'exp/log'}.get(x, x) for x in fam]
    rows.append(dict(system=name, dim=d, kind=kind, forced=forced, products=nprod if kind == 'polynomial' else None, functions=' + '.join(sorted(set(fam))), piecewise=pw))

import pandas as pd
d = pd.DataFrame(rows).sort_values(['kind', 'dim', 'system'])
d.to_csv('../notes/later/analog/bins.csv', index=False)
print(len(d), 'flows')
print(d.groupby('kind').system.count().to_string())
print('\nforced (explicit t):', d.forced.sum())
p = d[d.kind == 'polynomial']
print('\npolynomial, by dimension:', p.dim.value_counts().sort_index().to_dict())
print('polynomial, products (multiplier estimate):', p.products.value_counts().sort_index().to_dict())
easy = p[(p.dim == 3) & (~p.forced) & (p.products <= 3)]
print(f'\n3-D, autonomous, polynomial, <= 3 products: {len(easy)}'); print(', '.join(easy.system))
sm_ = d[d.kind == 'smooth function']
print('\nsmooth, by function family:'); print(sm_.functions.value_counts().to_string())
print('\nsmooth, 3-D, tanh or exp/log only:', ', '.join(sm_[(sm_.dim == 3) & sm_.functions.isin(['tanh', 'exp/log'])].system))
print('\npiecewise-linear:', ', '.join(d[d.kind == 'piecewise-linear'].system))
