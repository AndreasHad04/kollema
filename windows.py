"""windows.py: training windows of 128 voxels from the label files and the public scan, in the format that the trainer of atlas-mini-h reads (github.com/Qualzz/atlas-mini-h, MIT, Qualzz).

    python windows.py LABELS OUT --n 2000 [--split train] [--procs 8]            windows from every volume in proportion to its crops, at least 4, as for the small net of this release
    python windows.py LABELS OUT --each 200 [--volumes PHerc0125 PHerc0800]      as many from every volume

OUT/windows/train/*.npz hold ct, target (the 3 voxel band of every sheet, kept apart between neighbours), code (0 no answer, 1 near a sheet, 2 between two close sheets, 3 dark) and normal (x y z).
A sheet gets an answer only where the space on one side of it at least is trusted (code 1), the rule of meshes.py. With --doubt it gets one everywhere, as in version 1.1.
The band and its codes follow targets() of atlas-mini-h. With --fill the trusted space between two sheets gets an answer too (code 1, background). That made the small net worse, see the README"""
import argparse
import csv
import zlib
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

import sheets

W, M, N = 128, 8, sheets.N
HALF, SHELL, LATERAL, NEAR = 3., 4.5, 1.2, 2.5
FINE = np.arange(0, N - 1 + 1e-6, .5)


def trusted(c):
    """for every sheet the places where the space on one side of it at least has code 1"""
    t = c == 1
    return np.pad(t, ((1, 0), (0, 0), (0, 0))) | np.pad(t, ((0, 1), (0, 0), (0, 0)))


def points(h, ax, sure):
    """points z y x every half voxel on one sheet, its normal there, and whether the label is trusted there"""
    g = np.isfinite(h)
    f, w = np.where(g, h, 0), nd.map_coordinates(g.astype(np.float32), np.meshgrid(FINE, FINE, indexing='ij'), order=1)
    z = nd.map_coordinates(f, np.meshgrid(FINE, FINE, indexing='ij'), order=1)
    with np.errstate(invalid='ignore'):
        s = [np.nan_to_num(v) for v in np.gradient(h)]
    s = [nd.map_coordinates(v, np.meshgrid(FINE, FINE, indexing='ij'), order=1) for v in s]
    i, j = np.nonzero(w > .999)
    a, b = [k for k in (0, 1, 2) if k != ax]
    p, n = np.zeros((2, len(i), 3), np.float32)
    p[:, a], p[:, b], p[:, ax] = FINE[i], FINE[j], z[i, j]
    n[:, a], n[:, b], n[:, ax] = -s[0][i, j], -s[1][i, j], 1
    return p, n / np.linalg.norm(n, axis=1, keepdims=True), sure[np.rint(FINE[i]).astype(int), np.rint(FINE[j]).astype(int)]


def band(ct, P):
    """target, code and normal as atlas-mini-h wants them from the points of every sheet, in voxels of the window with its margin. Nothing is answered near a place that is not trusted"""
    size, core = W + 2 * M, (slice(M, -M),) * 3
    mask, good, owner, seed, vox = np.zeros((size,) * 3, bool), np.zeros((size,) * 3, bool), np.full((size,) * 3, -1, np.int32), np.zeros((3, size, size, size), np.float32), {}
    for i, (p, n, t) in enumerate(P):
        q = np.rint(p).astype(int)
        k = ((q >= 0) & (q < size)).all(1)
        if k.sum() < 50:
            continue
        q, n, t = q[k], n[k], t[k]
        good[tuple(q[t].T)] = True
        mask[tuple(q.T)], owner[tuple(q.T)], seed[(slice(None), *q.T)] = True, i, n[:, ::-1].T
        vox[i] = np.unique(q, axis=0)
    if not vox:
        return None
    dist, idx = nd.distance_transform_edt(~mask, return_indices=True)
    d1, idx = dist[core].astype(np.float32), idx[(slice(None), *core)]
    near, own = seed[:, idx[0], idx[1], idx[2]], owner[idx[0], idx[1], idx[2]]
    off = np.indices((W,) * 3) + M - idx
    along = off[2] * near[0] + off[1] * near[1] + off[0] * near[2]
    facing, d2, region = d1 ** 2 - along ** 2 <= LATERAL ** 2, np.full((W,) * 3, np.inf, np.float32), d1 <= SHELL
    third = np.zeros((3,) + (size,) * 3, bool)                            # the nearest other sheet is one or two further in the stack, so three groups are enough to find it
    for i, v in vox.items():
        third[i % 3][tuple(v.T)] = True
    D = [nd.distance_transform_edt(~t)[core].astype(np.float32) if t.any() else np.full((W,) * 3, np.inf, np.float32) for t in third]
    for c in range(3):
        w = region & (own % 3 == c)
        d2[w] = np.minimum(D[(c + 1) % 3], D[(c + 2) % 3])[w]
    d2[d2 > SHELL + HALF] = np.inf
    target = np.clip(np.minimum(1 - d1 / HALF, (d2 - d1) / HALF), 0, 1)
    code = np.where(region & facing, np.where(d2 - d1 < HALF, 2, 1), 0).astype(np.uint8)
    dark = ct < .5 * float(np.median(ct[d1 <= 1.]))
    code[(code == 0) & (d1 > SHELL) & dark] = 3
    good = good[idx[0], idx[1], idx[2]]
    code[region & ~good] = 0
    return np.rint(255 * target).astype(np.uint8), code, np.where(((d1 <= NEAR) & facing & good)[None], np.rint(127 * near), 0).astype(np.int8)


def one(job):
    f, volume, seed, out, fill, doubt = job
    rng = np.random.default_rng(seed)
    h, q = sheets.heights(f)
    at = rng.integers(M, N - W - M + 1, 3)
    name = out / ('_'.join([volume] + [f'{v:05d}' for v in (q['low'] + at)[::-1]]) + '.npz')
    if name.exists():
        return 1
    ct = sheets.scan(volume, q['low'] + at, W)
    if (ct == 0).mean() > .5:
        return 0
    sure = trusted(q['c']) | doubt
    r = band(ct, [(p - at + M, n, t) for p, n, t in (points(v, int(q['axis']), s) for v, s in zip(h, sure))])
    if r is None:
        return 0
    target, code, normal = r
    trust = sheets.labels(f)['code'][tuple(slice(a, a + W) for a in at)]
    code[trust == 2] = 0
    if fill:
        code[(trust == 1) & ((code == 0) | (code == 3))] = 1
    np.savez_compressed(name.with_suffix('.part.npz'), ct=ct, target=target, code=code, normal=normal)
    name.with_suffix('.part.npz').rename(name)
    return 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('labels', type=Path), ap.add_argument('out', type=Path), ap.add_argument('--n', type=int, default=2000), ap.add_argument('--split', default='train'), ap.add_argument('--each', type=int, default=0, help='as many windows from every volume, instead of --n'), ap.add_argument('--volumes', nargs='+'), ap.add_argument('--fill', action='store_true'), ap.add_argument('--doubt', action='store_true'), ap.add_argument('--procs', type=int, default=8), ap.add_argument('--seed', type=int, default=0)
    a = ap.parse_args()
    C = [r for r in csv.DictReader(open(sheets.HERE / 'crops.csv')) if r['split'] == a.split]
    out, V = a.out / 'windows' / ('train' if a.split == 'train' else 'validation'), sorted({r['volume'] for r in C})
    out.mkdir(parents=True, exist_ok=True)
    V, J = [v for v in V if not a.volumes or v in a.volumes], []
    total = sum(r['volume'] in V for r in C)
    for v in V:                                                           # the draw of one volume does not depend on the others
        L, rng = [r for r in C if r['volume'] == v], np.random.default_rng([a.seed, zlib.crc32(v.encode())])
        J += [(a.labels / r['part'] / f"{r['name']}.npz", v, int(rng.integers(1 << 40)), out, a.fill, a.doubt) for r in (L[i] for i in rng.integers(len(L), size=a.each or max(4, round(a.n * len(L) / total))))]
    with Pool(a.procs) as p:
        print('windows', sum(p.imap_unordered(one, J, chunksize=2)), 'of', len(J), 'from', len(V), 'volumes')


if __name__ == '__main__':
    main()
