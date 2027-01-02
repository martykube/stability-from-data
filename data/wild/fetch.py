"""Chain of custody for the wild data: where every file came from, when, and its SHA-256.

    python3 data/wild/fetch.py            # verify raw/ against the pinned hashes (no network)
    python3 data/wild/fetch.py --fetch    # download files missing from raw/ from their pinned source, then verify

Files whose licence allows it are committed in raw/ (in git); the rest are fetched from the pinned URL.
Some sources are living (the agency revises or extends the series): for those, the copy committed here is the
record used, and a fresh download will not match the hash; that is expected and is reported, never silently accepted.
Rules (notes/history/scope-and-schedule.md): every file was downloaded before the Jan 4 2027 freeze and not opened, plotted
or summarised until its predictions were signed; only size, file type and line count were checked at download.
Standard library only, so it runs anywhere."""
import hashlib, os, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, 'raw')

# file, sha256, url, retrieved (UTC), in git?, living source?, licence
MANIFEST = [
    ('laser-A.dat', '14faec41629ead4f45d9c055a4494269dd9122dd559594502c0c522dc98a9eb2',
     'https://web.archive.org/web/2015id_/http://www-psych.stanford.edu/~andreas/Time-Series/SantaFe/A.dat',
     '2026-12-21', False, False, 'Santa Fe competition, free for research (Weigend & Gershenfeld 1994); redistribution not stated, so fetched'),
    ('laser-A.cont', 'feebf2460cb8c945b87dde368cccde95a05ee06955827c4bec93f2043db6ec5e',
     'https://web.archive.org/web/2015id_/http://www-psych.stanford.edu/~andreas/Time-Series/SantaFe/A.cont',
     '2026-12-21', False, False, 'as laser-A.dat'),
    ('ecg-nsrdb-16265.hea', '9ebd1511ce2f0adb75cb587f55c8160b582ca35cac82abac6317516631c20079',
     'https://physionet.org/files/nsrdb/1.0.0/16265.hea', '2026-12-21', True, False, 'ODC Attribution 1.0 (PhysioNet)'),
    ('ecg-nsrdb-16265.dat', '7e4571cada2f59d583ba173b2bd7e7ade1184f6dffcbd378014319f94a21111b',
     'https://physionet.org/files/nsrdb/1.0.0/16265.dat', '2026-12-21', True, False, 'ODC Attribution 1.0 (PhysioNet)'),
    ('ecg-nsrdb-16265.atr', '0c93d556b0d3a69a9e40e92a2e70381780b92425c76075c1e69a933aefb640ba',
     'https://physionet.org/files/nsrdb/1.0.0/16265.atr', '2026-12-21', True, False, 'ODC Attribution 1.0 (PhysioNet)'),
    ('ecg-nsrdb-SHA256SUMS.txt', '69d41157fa37a69238772ae737bb1777ebfcaf3b2bdb8ade039d8f88ccaf58f7',
     'https://physionet.org/files/nsrdb/1.0.0/SHA256SUMS.txt', '2026-12-21', True, False, 'ODC Attribution 1.0 (PhysioNet)'),
    ('enso-nino34-ersstv5.txt', 'bedcd0683c07f7ccb2ae358a90cb39d57413dcc8881027e0c30a1811f6d58012',
     'https://www.cpc.ncep.noaa.gov/data/indices/ersst5.nino.mth.91-20.ascii', '2026-12-21', True, True, 'U.S. Government work, public domain (NOAA CPC)'),
    ('sunspots-silso-SN_m_tot_V2.0.csv', '89f7a2e6044d4b5f50d1d5fad1a0987d971b3bef5861b8244586319d5bfc1e79',
     'https://www.sidc.be/SILSO/DATA/SN_m_tot_V2.0.csv', '2026-12-30T22:15Z', True, True,
     'CC BY-NC 4.0 (SILSO, Royal Observatory of Belgium); cite SILSO World Data Center'),
    ('ghcnd-USW00094728.csv.gz', 'd1d09158c868036b86f83987358b72f626340279f4dbe071b756ccecf2b05248',
     'https://www.ncei.noaa.gov/pub/data/ghcn/daily/by_station/USW00094728.csv.gz', '2026-12-30T22:15Z', True, True,
     'U.S. Government work, public domain (NOAA NCEI GHCN-Daily; U.S. station); cite Menne et al. (2012)'),
    ('fred-DGS10.csv', '02b5ad9efccf4d4dee30896877eb5717284bd39573d1631a540d7020765322ae',
     'https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10', '2026-12-30T22:15Z', True, True,
     'Federal Reserve Board H.15 via FRED (St. Louis Fed); U.S. Government data, public domain; cite FRED'),
    # Bonn EEG (Andrzejak et al. 2001), sets A (Z.zip, healthy, eyes open) and E (S.zip, seizure). The host (UPF
    # Barcelona, nonlinear time series group) puts a browser challenge before downloads, so these are fetched by hand
    # (url None) from its downloads page for the 2001 paper; terms of redistribution not stated, so not committed.
    ('bonn/Z.zip', '584c7d81a783ef337619574da29fd13f1eecf4ccfdbf18899c8fcde58cd7a0b2', None, '2027-01-01', False, False,
     'redistribution not stated; cite Andrzejak et al., Phys. Rev. E 64, 061907 (2001)'),
    ('bonn/S.zip', '6d3880381b687529e2c0651e07368bb32fc1efc84cf69f52c0d6ffd85f86f92b', None, '2027-01-01', False, False,
     'as bonn/Z.zip'),
]


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def main():
    fetch = '--fetch' in sys.argv; os.makedirs(RAW, exist_ok=True); bad = 0
    # SHA256SUMS is the plain-text copy for sha256sum -c; it must say exactly what MANIFEST says
    sums = dict(l.split()[::-1] for l in open(os.path.join(os.path.dirname(RAW), 'SHA256SUMS')) if l.strip())
    if sums != {m[0]: m[1] for m in MANIFEST}:
        print('MISMATCH  SHA256SUMS and fetch.py MANIFEST disagree'); bad += 1
    for name, digest, url, when, in_git, living, lic in MANIFEST:
        p = os.path.join(RAW, name)
        if not os.path.exists(p) and in_git:
            print(f'MISSING   {name}  (committed: restore it with git checkout -- data/wild/raw/{name})'); bad += 1; continue
        if not os.path.exists(p) and url is None:
            print(f'MISSING   {name}  (download by hand: see data/wild/README.md)'); bad += 1; continue
        if not os.path.exists(p) and fetch:
            # download beside it, check the hash, and only then move it into place: a partial or revised download
            # never sits in raw/ under the pinned name
            tmp = p + '.part'
            req = urllib.request.Request(url, headers={'User-Agent': 'stability-from-data-fetch/1.0'})
            with urllib.request.urlopen(req, timeout=120) as r, open(tmp, 'wb') as f: f.write(r.read())
            if sha(tmp) != digest:
                os.remove(tmp)
                print(f'MISMATCH  {name}  (download differs from the pinned hash; not kept. Source {url})'); bad += 1; continue
            os.replace(tmp, p)
        if not os.path.exists(p): print(f'MISSING   {name}  (run with --fetch; source {url})'); bad += 1; continue
        ok = sha(p) == digest
        note = '' if ok else ('  (living source: the agency has revised it since; the committed copy is the record used)' if living else '')
        print(f"{'OK      ' if ok else 'MISMATCH'}  {name}{note}"); bad += not ok
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
