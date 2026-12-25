"""pairs.py: the table of pairs, drawn from the label files alone. python pairs.py LABELS OUT.csv.gz [--each 40]
apart 0: two points of one sheet. apart 1: two points on two sheets that touch (4 to 20 voxels between them, the papyrus between them weighs one sheet). Every point lies in a trusted place.
near: both points in one cube. far: two cubes, one sheet (its number can differ between the two).
straight_voxels is the straight line between the points, along_mm and along_voxels the way along the sheet: near, the shortest way over the mesh of the sheet (meshes.ways). far, the line on the large flat sheet that both cubes lie on, with the measure of this sheet in pieces.npz"""
import argparse
import csv
import gzip
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

import meshes
import sheets

HERE, N = Path(__file__).resolve().parent, 192
UM = {r['volume']: float(r['voxel_um']) for r in csv.DictReader(open(HERE / 'volumes.csv'))}
PIECES = {}


def measured(part, k, p, q, step=.25):
    """length of straight lines on large flat piece k of a part between nodes p and q (n, 2), in voxels. pieces.npz holds for every square of 32 x 32 nodes how long a step is in space, where a piece has a hole a step counts its usual length"""
    if not PIECES:
        PIECES.update(np.load(HERE / 'pieces.npz'))
        PIECES.update({v[:-6] + '_at': np.r_[0, np.cumsum(PIECES[v].prod(1))] for v in list(PIECES) if v.endswith('_shape')})
    (h, w), node = PIECES[part + '_shape'][k], int(PIECES[part + '_node'])
    m = PIECES[part][:, PIECES[part + '_at'][k]:PIECES[part + '_at'][k + 1]].reshape(3, h, w).astype(float)
    a, b, c = (np.where(m[0] > 0, v, u) for v, u in (((m[0] - 1) / 253 + .7, 1), ((m[1] - 1) / 253 + .7, 1), ((m[2] - 128) / 127, 0)))
    p, d = np.asarray(p, float), np.asarray(q, float) - np.asarray(p, float)
    n = int(np.ceil(np.abs(d).max() / 32 / step)) + 1
    x = ((p[:, None] + d[:, None] * ((np.arange(n) + .5) / n)[None, :, None]) / 32).astype(int)
    i, j = np.clip(x[..., 0], 0, h - 1), np.clip(x[..., 1], 0, w - 1)
    u, v = d[:, :1] * a[i, j], d[:, 1:] * b[i, j]
    return np.sqrt(np.maximum(u * u + v * v + 2 * u * v * c[i, j], 0)).mean(1) * node


def cube(job):
    f, each = job
    (h, q), rng = sheets.heights(f), np.random.default_rng(np.frombuffer(f.stem.encode()[-18:], np.uint8))
    n, ax, low = q['number'], int(q['axis']), q['low']
    ok = q['c'] == 1
    rest = [i for i in (0, 1, 2) if i != ax]

    def point(i, u, v):
        p = np.zeros((len(u), 3))
        p[:, rest[0]], p[:, rest[1]], p[:, ax] = u, v, h[i, u, v]
        return p + low
    R = []
    with np.errstate(invalid='ignore'):
        g = np.nonzero(ok & (h[1:] - h[:-1] >= 4) & (h[1:] - h[:-1] <= 20) & (h[:-1] >= 0) & (h[1:] < N))
        inside = (h >= 0) & (h < N)
    if len(g[0]):
        w = rng.integers(len(g[0]), size=each)
        i, u, v = (k[w] for k in g)
        a, b = point(i, u, v), point(i + 1, u, v)
        R += [('near', 1, n[p], n[p + 1], x, y, np.linalg.norm(x - y), '') for p, x, y in zip(i, a, b)]
    sure = (np.pad(ok, ((1, 0), (0, 0), (0, 0))) | np.pad(ok, ((0, 1), (0, 0), (0, 0)))) & inside
    on = []
    for i in rng.integers(len(n), size=4 * each):
        if sum(r[1] == 0 for r in R) >= each:
            break
        m = nd.label(sure[i])[0]                                          # both points in one unbroken trusted piece
        u, v = np.nonzero(m)
        if len(u) < 500:
            continue
        a, b = rng.integers(len(u), size=(2, 1))
        x, y = point(np.array([i]), u[a], v[a])[0], point(np.array([i]), u[b], v[b])[0]
        if m[u[a], v[a]] == m[u[b], v[b]] and np.linalg.norm(x - y) >= 60:
            R.append(('near', 0, n[i], n[i], x, y, np.linalg.norm(x - y), ''))
            on.append((len(R) - 1, i, u[a[0]], v[a[0]], u[b[0]], v[b[0]]))
    A = [(int(k[2]), int(k[3]), int(k[4]), point(np.array([i]), k[:1], k[1:2])[0], int(n[i])) for i, k in enumerate(q['anchor']) if k[0] >= 0 and np.isfinite(h[i, k[0], k[1]])]
    on, um = np.array(on, int).reshape(-1, 6), UM[f.stem.split('_z')[0]]
    for i in np.unique(on[:, 1]):
        L = on[on[:, 1] == i]
        for k, w in zip(L[:, 0], meshes.ways(h[i], L[:, 2:4], L[:, 4:6])):
            R[k] = (*R[k][:7], round(float(w) * um / 1000, 3), round(float(w), 1))
    return f.stem, R, A


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('labels', type=Path), ap.add_argument('out', type=Path), ap.add_argument('--each', type=int, default=40), ap.add_argument('--far', type=int, default=20), ap.add_argument('--procs', type=int, default=8)
    a = ap.parse_args()
    F, total, rng = sorted(p for d in a.labels.iterdir() if d.is_dir() for p in d.glob('*_z*_y*_x*.npz')), defaultdict(int), np.random.default_rng(0)
    sheets, where = defaultdict(list), {f.stem: f.parent.name for f in F}
    with Pool(a.procs) as p, gzip.open(a.out, 'wt', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('part kind apart number_a number_b za ya xa zb yb xb straight_voxels along_mm along_voxels'.split())

        def put(vol, kind, k, na, nb, x, y, d, mm='', along=''):
            w.writerow([vol, kind, k, na, nb, *(round(float(v), 1) for v in (*x, *y)), round(float(d), 1), mm, along])
            total[vol, kind, k] += 1
        for name, R, A in p.imap(cube, [(q, a.each) for q in F], chunksize=8):
            part = where[name]
            for r in R:
                put(part, *r)
            for piece, r, c, x, k in A:
                sheets[part, piece].append((r, c, x, k, name))
        for (vol, piece), L in sorted(sheets.items()):                    # one flat piece, two cubes
            um = UM[L[0][4].split('_z')[0]]
            if len(L) < 2:
                continue
            two = [[L[i] for i in rng.integers(len(L), size=2)] for _ in range(a.far * len(L) // 2)]
            two = [(p, q) for p, q in two if p[4] != q[4]]
            for (p, q), way in zip(two, measured(vol, piece, [p[:2] for p, _ in two], [q[:2] for _, q in two]) if two else []):
                far = np.linalg.norm(p[2] - q[2])
                way = max(float(way), far)                                # a place is known to one node of the large sheet, so a short way can come out under the straight line
                put(vol, 'far', 0, p[3], q[3], p[2], q[2], far, round(way * um / 1000, 1), round(way, 1))
    for k, v in sorted(total.items()):
        print(*k, v)
    assert total, f'no label files in {a.labels}, one folder a part is expected'
    print('pairs', sum(total.values()), 'two sheets', sum(v for k, v in total.items() if k[2]), 'one sheet', sum(v for k, v in total.items() if not k[2]))


if __name__ == '__main__':
    main()
