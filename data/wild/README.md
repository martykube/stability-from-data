# Wild-type data (phase 3)

Downloaded 2026-12-21, before the Jan 4 freeze. **Not opened, plotted or analysed** until the
selection reasons and predicted outcomes are written (notes/scope-and-schedule.md, wild-data rules).
Raw files live in `raw/` (not in git; verify with `sha256sum -c SHA256SUMS` from `raw/`).

| File | What | Source | Licence |
|---|---|---|---|
| `laser-A.dat`, `laser-A.cont` | Santa Fe competition data set A: far-infrared NH3 laser intensity, 1,000 + 9,093 samples | Santa Fe Time Series Competition page (A. Weigend, Stanford), via the Internet Archive: `web.archive.org/web/2015id_/http://www-psych.stanford.edu/~andreas/Time-Series/SantaFe/` | Distributed freely for research by the competition; cite Weigend & Gershenfeld (1994), *Time Series Prediction*, and Hübner et al. for the laser |
| `ecg-nsrdb-16265.{hea,dat,atr}` | MIT-BIH Normal Sinus Rhythm Database, record 16265 (the first record), 2 ECG leads, 128 Hz, ~24 h; beat annotations | PhysioNet, `physionet.org/files/nsrdb/1.0.0/` (SHA-256 matches PhysioNet's SHA256SUMS) | Open Data Commons Attribution 1.0; cite Goldberger et al. (2000), PhysioNet |
| `enso-nino34-ersstv5.txt` | Monthly Niño 3.4 sea-surface temperature and anomaly (ERSSTv5, 1991-2020 base), 1950 onward | NOAA Climate Prediction Center, `cpc.ncep.noaa.gov/data/indices/ersst5.nino.mth.91-20.ascii` | U.S. Government work, public domain |

Selection rules, so no record was picked by looking at it: laser = the competition's own series;
ECG = the database's first record; ENSO = NOAA's official monthly index (public domain).
The ECG lead and time window, and the ENSO column, are chosen in the prediction note before running.
