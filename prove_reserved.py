"""prove_reserved.py LABELS [--procs 8]: nothing in this set comes from the highest third of the 13 scrolls that the 3D ink prize keeps back.

Read are every label file of these scrolls (highest plane of any sheet, also where a sheet is drawn over the edge of its crop), blocks.csv (the piece of the scan that winding surface model v3 read for the count, one line a block),
small_net_windows.csv (the windows the net learned from) and reserved.csv (planes of every scan, first plane of its reserved third). One line a scroll.
Ends with an error when a plane crosses, when a crop does not lie in the block it was counted in, when a label file is there that crops.csv does not name, or when a scroll is there without its scan in reserved.csv.
With only some of the archives unpacked it checks the files that are there, for the others their place in crops.csv, and says how many are missing"""
import argparse
import csv
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import sheets

HERE, N = Path(__file__).resolve().parent, 192


def top(f):
    """highest plane that any sheet of a label file touches"""
    h, q = sheets.heights(f)
    z, ok = int(q['low'][0]), np.isfinite(h)
    return z + (int(np.ceil(h[ok].max())) if q['axis'] == 0 else int(np.flatnonzero(ok.any((0, 2)))[-1]))


def table(name):
    return list(csv.DictReader(open(HERE / name)))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('labels', type=Path), ap.add_argument('--procs', type=int, default=8)
    a = ap.parse_args()
    url = {r['volume']: r['url'] for r in table('volumes.csv')}
    crops, blocks, seen, wrong, away, total = {}, {}, {}, [], 0, 0
    for r in table('crops.csv'):
        crops.setdefault(r['volume'], []).append(r)
    for r in table('blocks.csv'):
        blocks.setdefault(r['volume'], []).append([int(r[k]) for k in ('z', 'y', 'x', 'side')])
    for r in table('small_net_windows.csv'):
        seen.setdefault(r['volume'], []).append(int(r['z']) + 128)
    print(f"{'scroll':12s}{'crops':>7s}{'highest label':>15s}{'highest read by v3':>20s}{'highest of the net':>20s}{'reserved from':>15s}{'planes between':>16s}")
    for r in table('reserved.csv'):
        v, first = r['scroll'], int(r['reserved_from'])
        assert first == -(-2 * int(r['planes']) // 3), v
        if v not in crops:
            print(f'{v:12s}{0:7d}')
            continue
        if r['scan'] not in re.findall(r'\d{14}', url[v]):
            wrong.append(f'{v}: its crops come from another scan than reserved.csv names')
        B = np.array(blocks.get(v, np.zeros((0, 4), int)))
        for c in crops[v]:
            p = np.array([int(c[k]) for k in 'zyx'])
            if not ((B[:, :3] <= p) & (p + N <= B[:, :3] + B[:, 3:])).all(1).any():
                wrong.append(f"{c['name']}: in no block of blocks.csv")
        F = {a.labels / c['part'] / f"{c['name']}.npz": int(c['z']) + N - 1 for c in crops[v]}
        here = [f for f in F if f.exists()]
        away, total = away + len(F) - len(here), total + len(F)
        more = [f for d in {f.parent for f in F} if d.is_dir() for f in d.glob('*.npz') if f not in F]
        wrong += [f'{f}: a label file that crops.csv does not name' for f in more]
        with Pool(a.procs) as p:
            high = max(p.map(top, here, chunksize=16) + [z for f, z in F.items() if f not in here])
        read, net = int((B[:, 0] + B[:, 3]).max()) - 1 if len(B) else 0, max(seen.get(v, [0])) - 1
        print(f'{v:12s}{len(crops[v]):7d}{high:15,d}{read:20,d}{net:20,d}{first:15,d}{first - max(high, read, net):16,d}')
        if max(high, read, net) >= first:
            wrong.append(f'{v}: plane {max(high, read, net)} lies in the reserved third, from {first}')
    for v in {re.sub(r'\D', '', r['scroll']) for r in table('reserved.csv')}:
        for c in crops:
            if re.sub(r'\D', '', c) == v and c not in {r['scroll'] for r in table('reserved.csv')}:
                wrong.append(f'{c}: a listed scroll under another name')
    if wrong:
        print(len(wrong), 'faults,', *wrong[:5], sep='\n')
        sys.exit(1)
    if away:
        print(f'{away:,} of the {total:,} label files of these scrolls are not in {a.labels}, for them only the place in crops.csv was checked. Nothing found that reaches a reserved third.')
    else:
        print('No label, nothing the count read and no window of the net reaches a reserved third.')
