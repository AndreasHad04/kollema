"""prove_reserved.py origins.csv|CUBES_DIR [--online]: no cube comes from the highest third of the 13 scrolls that the 3D ink prize keeps back.

With origins.csv it takes a second and needs no download: the table names the scan, the level and the first voxel of every cube.
With a folder of cubes read are the cards of all cubes (volume, level, origin, shape) and reserved.csv (planes of the original volume of every scroll and the first plane of its reserved third). A cube was counted out of crops that reach 64 voxels over its rim, so these 64 count as part of it.
With --online the number of planes is asked from the public volumes too. One line a scroll. Ends with an error when a cube crosses, when a card names another volume of a prize scroll than reserved.csv, or when two thirds of the planes are not the plane the table says"""
import argparse
import csv
import json
import math
import sys
import urllib.request
from pathlib import Path

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('cubes', type=Path), ap.add_argument('--online', action='store_true'), ap.add_argument('--table', type=Path, help='write the table as csv')
a = ap.parse_args()
R = {r['scroll']: r for r in csv.DictReader(open(Path(__file__).resolve().parent / 'reserved.csv'))}
if a.cubes.suffix == '.csv':
    C = [dict(name=r['cube'], scroll=r['cube'].split('_')[0], volume=r['scan'].rsplit('/', 1)[0], level=int(r['scan'].rsplit('/', 1)[1]), origin_zyx=[int(r[k]) for k in 'zyx'], shape=[512] * 3)
         for r in csv.DictReader(open(a.cubes, newline=''))]
else:
    C = [json.loads(f.read_text()) for f in sorted(a.cubes.glob('*.zarr/.zattrs'))]
bad, rows = [], []
for s, r in sorted(R.items()):
    planes, first = int(r['planes']), int(r['reserved_from'])
    if first != math.ceil(2 * planes / 3):
        bad.append(f'{s}: two thirds of {planes} planes are not {first}')
    mine = [c for c in C if c['scroll'] == s]
    for c in mine:
        if f"/{r['scan']}-" not in c['volume']:
            bad.append(f"{c['name']}: volume {c['volume']} is not scan {r['scan']}")
    if a.online and mine:
        n = json.load(urllib.request.urlopen(mine[0]['volume'] + '/0/.zarray', timeout=60))['shape'][0]
        if n != planes:
            bad.append(f'{s}: the public volume has {n} planes, the table says {planes}')
    top = max(((c['origin_zyx'][0] + c['shape'][0]) * 2 ** c['level'] for c in mine), default=None)
    read = max(((c['origin_zyx'][0] + c['shape'][0] + 64) * 2 ** c['level'] for c in mine), default=None)
    if read is not None and read > first:
        bad.append(f'{s}: a cube reaches plane {read}, the reserved third begins at {first}')
    rows.append(dict(scroll=s, scan=r['scan'], planes=planes, reserved_from=first, cubes=len(mine), highest_plane_of_a_cube='' if top is None else top - 1, highest_plane_read='' if read is None else read - 1, planes_left_free='' if read is None else first - read))
    print(f"{s} planes {planes} reserved from {first} | cubes {len(mine)}" + ('' if top is None else f' highest plane {top - 1}, with the 64 read round it {read - 1}, {first - read} below the third'))
print('cubes of these 13 scrolls', sum(r['cubes'] for r in rows), 'of other scrolls', len(C) - sum(r['cubes'] for r in rows))
if a.table:
    with open(a.table, 'w', newline='') as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader(), w.writerows(rows)
if bad or not C:
    sys.exit('\n'.join(bad) or 'no cubes there')
print('nothing of a reserved third in any cube')
