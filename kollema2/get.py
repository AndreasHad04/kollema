"""get.py: fetches cubes of KOLLEMA 2 from the release and checks them.

  python get.py PHerc0841_z09216_y03072_x03072     one cube (about 32 MB), several names are fine
  python get.py --papyrus PHerc0841                every cube of one papyrus
  python get.py --hard                             the cubes from the hardest third
  python get.py --all                              all 100 (3.2 GB)
  python get.py --list                             names, sizes, papyrus

Files go to cubes/, sheets/ and pictures/ under --to (here by default). A cube that is there and whole is not fetched again.
Needs nothing but Python 3.8 or newer."""
import argparse, csv, hashlib, sys, urllib.request, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = 'https://github.com/AndreasHad04/kollema/releases/download/v2.0/'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def fetch(row, to, keep):
    name = row['cube']; mark = to / 'cubes' / f'{name}.zarr' / '.zattrs'; done = to / '.got' / name
    if done.exists() and mark.exists() and done.read_text() == row['sha256']: print(name, 'is there'); return True
    z = to / f'{name}.zip'; part = z.with_suffix('.part')
    if not (z.exists() and sha(z) == row['sha256']):
        with urllib.request.urlopen(BASE + z.name, timeout=60) as r, open(part, 'wb') as f:
            for b in iter(lambda: r.read(1 << 20), b''): f.write(b)
        if sha(part) != row['sha256']: part.unlink(); print(name, 'came broken, run it again'); return False
        part.replace(z)
    with zipfile.ZipFile(z) as f:
        if any(n.startswith('/') or '..' in n.split('/') for n in f.namelist()): sys.exit(f'{z.name} holds a strange path')
        f.extractall(to)
    done.parent.mkdir(exist_ok=True); done.write_text(row['sha256'])
    if not keep: z.unlink()
    print(name, f"{int(row['bytes']) / 1e6:.0f} MB"); return True


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cube', nargs='*'); ap.add_argument('--papyrus'); ap.add_argument('--hard', action='store_true'); ap.add_argument('--all', action='store_true')
    ap.add_argument('--list', action='store_true'); ap.add_argument('--to', type=Path, default=Path('.')); ap.add_argument('--keep-zip', action='store_true'); a = ap.parse_args()
    with open(HERE / 'archives.csv', newline='') as f: rows = list(csv.DictReader(f))
    names = {r['cube'] for r in rows}; bad = [c for c in a.cube if c not in names]
    if bad: sys.exit('no such cube: ' + ', '.join(bad) + '  (--list shows them all)')
    pick = [r for r in rows if a.all or a.list or r['cube'] in a.cube or (a.papyrus and r['papyrus'] == a.papyrus) or (a.hard and r['hard'] == '1')]
    if a.list:
        for r in pick: print(r['cube'], f"{int(r['bytes']) / 1e6:6.0f} MB", 'hard' if r['hard'] == '1' else '')
        sys.exit()
    if not pick: ap.print_help(); sys.exit(1)
    print(len(pick), 'cubes,', round(sum(int(r['bytes']) for r in pick) / 1e6), 'MB'); a.to.mkdir(parents=True, exist_ok=True)
    sys.exit(0 if all([fetch(r, a.to, a.keep_zip) for r in pick]) else 1)
