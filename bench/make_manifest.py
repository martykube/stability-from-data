"""Manifest of the scored board records (data/DATASETS.md, circuit boards).

Lists every record taken on or after the freeze date under the board data folder, with its board, session, setting, rep,
firmware, use and SHA-256, and writes data/bench/MANIFEST.csv. The manifest is committed before any method runs on those
records; --check later confirms that every listed file is still there with the same hash.

  python bench/make_manifest.py                      # write data/bench/MANIFEST.csv (refuses to overwrite without --force)
  python bench/make_manifest.py --check              # verify the committed manifest against the files
  python bench/make_manifest.py --after 2026-12-27 --out /tmp/m.csv   # dry run on the bring-up records

Rules, from data/DATASETS.md:
- Only records started on or after --after are listed; by default that is the freeze, the time the annotated v1.0.0 tag
  was made (the script stops if there is no such tag yet). Bring-up records are earlier and only counted.
- Firmware filter: jerk fw 0.3, Lorenz fw 0.2. Any other version, a record with frames missing a channel (have not all true)
  or a record that does not load is listed with use 'excluded' and the reason.
- Jerk runs: rep 0 of each setting is the key record ('key'), reps 1-4 are 'scored', any further rep is excluded.
- Lorenz runs are 'scored' (the key comes from the calibration, fit_cal.py). Calibrations are 'cal'; noise-floor and other
  records are 'diagnostic'.
- Session: the id capture.py writes in the meta (since 2026-12-29, both board repos). A record without one (older
  captures, a single cal or run) is grouped by start time: a gap of more than --gap minutes (default 30) between
  consecutive such records starts a new session, named <circuit>-<board>-<start of its first record>-bytime.
"""
import argparse, csv, glob, hashlib, json, os, sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import numpy as np

FW = {'jerk': '0.3', 'lorenz': '0.2'}
COLS = ['path', 'circuit', 'board', 'session', 'kind', 'setting', 'rep', 'fw', 'started', 'use', 'reason', 'bytes', 'sha256']
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def when(s):
    t = datetime.fromisoformat(s)
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def read(p, root):
    circuit = os.path.relpath(p, root).split(os.sep)[0]
    r = dict(path=os.path.relpath(p, root), circuit=circuit, board='', session='', kind='', setting='', rep='', fw='',
             started='', use='', reason='', bytes=os.path.getsize(p), sha256=sha256(p))
    try:
        z = np.load(p, allow_pickle=False)
        meta = json.loads(str(z['meta'])); have = z['have']; ncol = z['codes'].shape[1]
    except Exception as e:  # unreadable record: listed and excluded, never dropped silently
        r.update(use='excluded', reason=f'does not load: {type(e).__name__}')
        # names end ...Z (UTC, capture.py from 2026-12-31) or are pi5 local time (Europe/London) before that
        name = os.path.basename(p); tz = timezone.utc if name[15:16] == 'Z' else ZoneInfo('Europe/London')
        r['started'] = datetime.strptime(name[:15], '%Y%m%d-%H%M%S').replace(tzinfo=tz).isoformat()
        return r
    r.update(board=meta.get('board', ''), kind=meta.get('kind', ''), setting=meta.get('sel', ''), rep=meta.get('rep', ''),
             fw=meta.get('fw', ''), started=when(meta['started']).isoformat(), session=meta.get('session') or '')
    if circuit not in FW: r.update(use='excluded', reason=f'unknown circuit {circuit}')
    elif r['fw'] != FW[circuit]: r.update(use='excluded', reason=f"firmware {r['fw'] or 'missing'}, not {FW[circuit]}")
    elif ncol != 3 or not have.all(): r.update(use='excluded', reason=f'missing channels in {int((~have).sum())} frames')
    elif r['kind'] == 'cal': r['use'] = 'cal'
    elif r['kind'] != 'run': r['use'] = 'diagnostic'
    elif circuit == 'lorenz': r['use'] = 'scored'
    elif r['rep'] == 0: r['use'] = 'key'
    elif 1 <= int(r['rep']) <= 4: r['use'] = 'scored'
    else: r.update(use='excluded', reason=f"rep {r['rep']}: only reps 0-4 are in the protocol")
    return r


def sessions(rows, gap_min):
    by = {}
    for r in rows: by.setdefault((r['circuit'], os.path.dirname(r['path'])), []).append(r)
    for (circuit, folder), rs in by.items():
        rs.sort(key=lambda r: r['started']); last = name = None
        for r in rs:
            t = when(r['started'])
            if r['session']: last = None; continue  # id written by capture.py
            if last is None or (t - last).total_seconds() > 60 * gap_min:
                name = f"{circuit}-{os.path.basename(folder)}-{t.astimezone(timezone.utc):%Y%m%dT%H%MZ}-bytime"
            r['session'] = name; last = t


def check(path, root):
    bad = 0; n = 0
    for r in csv.DictReader(open(path)):
        n += 1; p = os.path.join(root, r['path'])
        if not os.path.exists(p): print('MISSING', r['path']); bad += 1
        elif sha256(p) != r['sha256']: print('CHANGED', r['path']); bad += 1
    print(f'{n} records checked, {bad} missing or changed'); return bad == 0


def freeze_time(tag='v1.0.0'):
    """The freeze: the time the annotated tag was made (not the time of the commit it points to, which can be older)."""
    import subprocess
    r = subprocess.run(['git', '-C', HERE, 'for-each-ref', f'refs/tags/{tag}', '--format=%(objecttype) %(taggerdate:iso-strict)'],
                       capture_output=True, text=True)
    out = r.stdout.strip()
    if r.returncode or not out: sys.exit(f'no {tag} tag yet: the freeze has not happened, so there are no scored records (pass --after for a dry run)')
    kind, _, when_ = out.partition(' ')
    if kind != 'tag' or not when_: sys.exit(f'{tag} is a lightweight tag: make the freeze tag annotated (git tag -a), so it carries its own time')
    return when_


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', default=os.environ.get('BENCH_DATA', '/data/marty/bench-data'))
    ap.add_argument('--after', default=None, help='first UTC date (or ISO time) whose records are listed; default: the v1.0.0 tag')
    ap.add_argument('--gap', type=float, default=30, help='minutes between records that start a new session')
    ap.add_argument('--out', default=os.path.join(HERE, 'data', 'bench', 'MANIFEST.csv'))
    ap.add_argument('--force', action='store_true', help='overwrite an existing manifest')
    ap.add_argument('--check', action='store_true', help='verify the manifest at --out against the files')
    a = ap.parse_args()
    if a.check: sys.exit(0 if check(a.out, a.root) else 1)
    if os.path.exists(a.out) and not a.force: sys.exit(f'{a.out} exists; the committed manifest is not rewritten (use --force)')
    if a.after is None: a.after = freeze_time()
    cut = when(a.after if 'T' in a.after else a.after + 'T00:00:00+00:00')
    print(f'listing records started on or after {a.after}')
    files = sorted(glob.glob(os.path.join(a.root, '*', '*', '*.npz')))
    rows = [read(p, a.root) for p in files]
    early = [r for r in rows if when(r['started']) < cut]; rows = [r for r in rows if when(r['started']) >= cut]
    sessions(rows, a.gap)
    rows.sort(key=lambda r: (r['circuit'], r['path']))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, 'w', newline='') as f:
        w = csv.DictWriter(f, COLS, lineterminator='\n'); w.writeheader(); w.writerows(rows)
    print(f'{len(files)} records under {a.root}; {len(early)} before {cut.isoformat()} (bring-up, not listed); {len(rows)} listed in {a.out}')
    tally = {}
    for r in rows: tally.setdefault((r['session'], r['use']), 0); tally[(r['session'], r['use'])] += 1
    for s in sorted({r['session'] for r in rows}):
        print(' ', s, ', '.join(f'{u} {tally[(s, u)]}' for u in ('key', 'scored', 'cal', 'diagnostic', 'excluded') if (s, u) in tally))
    why = {}
    for r in rows:
        if r['use'] == 'excluded': why[r['reason']] = why.get(r['reason'], 0) + 1
    for k, n in sorted(why.items()): print(f'  excluded {n}: {k}')


if __name__ == '__main__':
    main()
