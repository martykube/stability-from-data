# So et al. 1996, Fig. 3: reproduced, then extended (2026-12-16)

`bench/so_ikeda.py`, `so_ikeda_vs_local.py`, `so_ikeda_check.py`; outputs `results/so-ikeda-*.txt`. Ikeda map, scalar series, 1024 points, 2 delays.

**Reproduced (24 records, 300 random matrices; the paper used 10,000).** Fixed point at 0.529 (true 0.5328, paper 0.53). Tallest peak at the true point: 92 % / 67 % / 25 % of records at noise 0 / 15 % / 50 % of the radius. Above all 20 surrogates: 100 % / 88 % / 12 %. Same pattern as Fig. 3. The paper shows one record per noise level, so hit rates have no counterpart there. Absolute peak heights not compared (normalisation not given).

**Their stability recipe is right, our shortcut was wrong:** average S over points that LAND in the peak, not points that start near it. Clean data: -2.71 vs -0.54 (true -2.39).

**Extended (60 records, 5 noise levels).** Against a straight-line and a quadratic local fit that need a neighbourhood size k (not tuned, all shown):
- Location: all similar, about 0.3-1 % of the radius to 5 % noise, about 2 % at 15 %.
- Finding the point at 15 % noise: line 75-100 %, quadratic 33-95 %, So 75 %. Best at large k.
- Unstable eigenvalue: best local fits 16-20 % off to 5 % noise, 34-37 % at 15 %; So 35-79 %.
- The quadratic fit shows no clear advantage over the straight line here.

**Why 16-20 % even without noise:** two delays do not unfold this attractor. Near the fixed point, pieces from elsewhere overlap (fit residual stays 0.04-0.06 however small the neighbourhood). With the full state the same fit gives -2.389 (200,000 points) and -2.188 (1024 points). Three delays remove the overlap with long records but add a spurious third eigenvalue, which must be told apart from the true ones.

**Limits:** So run with 300 matrices and one kappa (5, theirs); our peak-picking rule is ours; the line's and quadratic's best k was read off knowing the truth. One map.

**To carry over:** surrogates for every method; check the embedding (residual floor) before trusting eigenvalues; identify spurious eigenvalues.
