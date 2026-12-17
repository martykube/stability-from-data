"""TISEAN `upo` as an estimator. Build: bench/tisean/README.md. It sees ONE signal with delay 1, so the record is thinned to every `step`-th sample.
Candidates [(x, accuracy in std, growth rate)], best accuracy first; growth = log(stability) / (step dt). It gives no other eigenvalue."""
import os, subprocess, tempfile
import numpy as np
_HERE = os.path.dirname(os.path.abspath(__file__))
UPO = os.environ.get('TISEAN_UPO') or os.path.join(_HERE, '..', 'tisean', 'bin', 'upo')  # built by bench/tisean/build-upo.sh


def upo(x, dt, step=10, m=3, v=.1, trials=200, timeout=300):
    y = np.asarray(x)[::step]; sd = y.std()
    with tempfile.TemporaryDirectory() as d:
        np.savetxt(f'{d}/x.dat', (y - y.mean()) / sd, '%.7g')
        p = subprocess.run([UPO, f'-m{m}', f'-v{v}', '-p1', f'-n{trials}', '-V0', 'x.dat'], cwd=d, capture_output=True, text=True, timeout=timeout)
    if p.returncode: raise RuntimeError(p.stderr[-300:])
    out = []; L = [l.split() for l in p.stdout.splitlines() if l.strip()]
    for i, l in enumerate(L):
        if l[0] == 'period':
            per, acc, st = L[i + 1]; st = float(st); out.append((float(L[i + 2][1]) * sd + y.mean(), float(acc), np.log(st) / (step * dt) if st > 0 else np.nan))
    return sorted(out, key=lambda c: c[1])
