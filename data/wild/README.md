# Wild-type data (phase 3)

Downloaded 2026-12-21, before the Jan 4 freeze. **Not opened, plotted or analysed** until the
selection reasons and predicted outcomes are written (notes/history/scope-and-schedule.md, wild-data rules).
**Chain of custody:** `fetch.py` pins every file's source URL, retrieval date, licence and SHA-256 (`SHA256SUMS` is
the same list). `python3 data/wild/fetch.py` verifies `raw/`; `--fetch` downloads what is missing from the pinned
source. Files whose licence allows redistribution are committed in `raw/`; the Santa Fe files (redistribution not
stated) are fetched from their Internet Archive snapshot. Living sources (ENSO, sunspots, GHCN, FRED) are revised by
their agencies, so the committed copy is the record used.

| File | What | Source | Licence |
|---|---|---|---|
| `laser-A.dat`, `laser-A.cont` | Santa Fe competition data set A: far-infrared NH3 laser intensity, 1,000 + 9,093 samples | Santa Fe Time Series Competition page (A. Weigend, Stanford), via the Internet Archive: `web.archive.org/web/2015id_/http://www-psych.stanford.edu/~andreas/Time-Series/SantaFe/` | Distributed freely for research by the competition; cite Weigend & Gershenfeld (1994), *Time Series Prediction*, and Hübner et al. for the laser |
| `ecg-nsrdb-16265.{hea,dat,atr}` | MIT-BIH Normal Sinus Rhythm Database, record 16265 (the first record), 2 ECG leads, 128 Hz, ~24 h; beat annotations | PhysioNet, `physionet.org/files/nsrdb/1.0.0/` (SHA-256 matches PhysioNet's SHA256SUMS) | Open Data Commons Attribution 1.0; cite Goldberger et al. (2000), PhysioNet |
| `enso-nino34-ersstv5.txt` | Monthly Niño 3.4 sea-surface temperature and anomaly (ERSSTv5, 1991-2020 base), 1950 onward | NOAA Climate Prediction Center, `cpc.ncep.noaa.gov/data/indices/ersst5.nino.mth.91-20.ascii` | U.S. Government work, public domain |
| `sunspots-silso-SN_m_tot_V2.0.csv` | Monthly mean total sunspot number, version 2.0, 1749 onward | SILSO World Data Center, Royal Observatory of Belgium, `sidc.be/SILSO/DATA/SN_m_tot_V2.0.csv` (retrieved 2026-12-30) | CC BY-NC 4.0; cite SILSO |
| `ghcnd-USW00094728.csv.gz` | GHCN-Daily, New York Central Park (USW00094728), all elements | NOAA NCEI, `ncei.noaa.gov/pub/data/ghcn/daily/by_station/` (retrieved 2026-12-30) | U.S. Government work, public domain; cite Menne et al. (2012) |
| `fred-DGS10.csv` | 10-year U.S. Treasury constant-maturity yield, daily, 1962 onward | Federal Reserve Board H.15, via FRED (St. Louis Fed), series DGS10 (retrieved 2026-12-30) | U.S. Government data, public domain; cite FRED |

Added 2026-12-30 (Marty: more wild data, from "should work" to "no way"): the three files above, downloaded and
hashed only (size, type and line count checked; no values looked at).

Selection rules, so no record was picked by looking at it: laser = the competition's own series;
ECG = the database's first record; ENSO = NOAA's official monthly index (public domain).
Sunspots = SILSO's official monthly series, whole record; weather = Central Park, a long-running, widely used U.S.
first-order station, picked by name before download; Treasury = the Fed's benchmark 10-year yield, whole record.
The ECG lead and time window, the ENSO column, the GHCN element and the Treasury signal (level or daily change) are
chosen in the prediction note before running.

**Bonn epilepsy EEG** (Andrzejak et al., Phys. Rev. E 64, 061907, 2001), added 2027-01-01: sets A (`raw/bonn/Z.zip`,
healthy volunteers, eyes open) and E (`raw/bonn/S.zip`, during seizures), chosen before download as the paper's
classic control-against-seizure pair. Each zip holds 100 single-channel segments of 4097 samples (23.6 s at
173.61 Hz). The host (the nonlinear time series group, now at UPF Barcelona) puts a browser challenge before
downloads, so the files are fetched by hand from its downloads page for the 2001 paper; redistribution is not
stated, so they are not committed. All five sets were downloaded; only A and E are pinned. Checked at download:
SHA-256, 100 files per zip, 4097 lines per file; no values looked at.

Dropped: NMR laser (Kantz & Schreiber) dropped: no public source found, and it is
stroboscopic (map) data.
