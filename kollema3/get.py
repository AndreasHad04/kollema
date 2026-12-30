"""get.py: fetches cubes of KOLLEMA 3 from the release, checks them and writes them out in the form of the first hundred.

  python get.py PHerc0211_z05760_y04032_x03456     one cube, several names are fine
  python get.py --papyrus PHerc0211                every cube of one papyrus
  python get.py --hard                             the cubes from the hardest places
  python get.py --all                              everything
  python get.py --list                             names, papyrus, archive

Up to ten cubes of one papyrus share an archive of up to 115 MB, so a single cube brings its archive too. PHerc0332_z07488_y02304_x02304 has one of its own, 11 MB, good for a first look. Out of the archives come sheets/ (tifxyz, in VC3D: File, Stores, Import from Folder), pictures/, fix_here/ (where a person should look first)
small/, the cubes in a small form of about 5 MB, and KOLLEMA3.txt, which says what each folder holds and how to read it. cubes.py writes each of them out as cubes/NAME.zarr (about 50 MB), the arrays equal to those the count wrote, to the last voxel. --small leaves that out.
Files go under --to (here by default). Needs Python 3.11 or newer and: pip install numpy zarr"""
import argparse, csv, hashlib, sys, urllib.error, urllib.request, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = 'https://github.com/AndreasHad04/kollema/releases/download/v3.0/'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def fetch(name, want, to, keep):
    done = to / '.got' / name
    if done.exists() and done.read_text() == want: print(name, 'is there'); return True
    z = to / name; part = z.with_suffix('.part')
    if not (z.exists() and sha(z) == want):
        try:
            with urllib.request.urlopen(BASE + name, timeout=60) as r, open(part, 'wb') as f:
                for b in iter(lambda: r.read(1 << 20), b''): f.write(b)
        except (urllib.error.URLError, OSError) as e: print(name, 'could not be fetched:', e, '(run it again, what is there stays)'); return False
        if sha(part) != want: part.unlink(); print(name, 'came broken, run it again'); return False
        part.replace(z)
    with zipfile.ZipFile(z) as f:
        if any(n.startswith('/') or '..' in n.split('/') for n in f.namelist()): sys.exit(f'{name} holds a strange path')
        f.extractall(to)
    done.parent.mkdir(exist_ok=True); done.write_text(want)
    if not keep: z.unlink()
    print(name, 'fetched'); return True


if __name__ == '__main__':
    if sys.version_info < (3, 11): sys.exit('needs Python 3.11 or newer, this is ' + sys.version.split()[0])
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cube', nargs='*'); ap.add_argument('--papyrus'); ap.add_argument('--hard', action='store_true'); ap.add_argument('--all', action='store_true'); ap.add_argument('--small', action='store_true')
    ap.add_argument('--list', action='store_true'); ap.add_argument('--to', type=Path, default=Path('.')); ap.add_argument('--keep-zip', action='store_true'); a = ap.parse_args()
    with open(HERE / 'archives.csv', newline='') as f: rows = list(csv.DictReader(f))
    names = {r['cube'] for r in rows}; bad = [c for c in a.cube if c not in names]
    if bad: sys.exit('no such cube: ' + ', '.join(bad) + '  (--list shows them all)')
    papyri = sorted({r['papyrus'] for r in rows})
    if a.papyrus and a.papyrus not in papyri: sys.exit(f'no such papyrus: {a.papyrus}. There are: ' + ', '.join(papyri))
    pick = [r for r in rows if a.all or a.list or r['cube'] in a.cube or (a.papyrus and r['papyrus'] == a.papyrus) or (a.hard and r['hard'] == '1')]
    if a.list:
        for r in pick: print(r['cube'], r['zip'], 'hard' if r['hard'] == '1' else '')
        sys.exit()
    if not pick: ap.print_help(); sys.exit(1)
    if not a.small:                                                        # asked before anything is fetched
        sys.path.insert(0, str(HERE))
        try: import cubes
        except ImportError as e: sys.exit(f'{e}. First: pip install numpy zarr   (--small fetches the cubes without writing them out and needs neither)')
    Z = {r['zip']: r for r in pick}
    print(len(pick), 'cubes in', len(Z), 'archives,', round(sum(int(r['bytes']) for r in Z.values()) / 1e6), 'MB'); a.to.mkdir(parents=True, exist_ok=True)
    ok = [fetch(z, r['sha256'], a.to, a.keep_zip) for z, r in sorted(Z.items())]
    if not a.small:
        (a.to / 'cubes').mkdir(exist_ok=True)
        for r in pick:
            s = a.to / 'small' / f"{r['cube']}.npz"
            if s.exists() and not (a.to / 'cubes' / f"{r['cube']}.zarr" / '.zattrs').exists(): cubes.grow(s, a.to / 'cubes'); print(r['cube'], 'written')
    sys.exit(0 if all(ok) else 1)
