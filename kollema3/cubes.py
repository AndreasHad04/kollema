"""KOLLEMA 3: cubes of papyrus with a number on every winding. One cube as arrays, axes z y x, on the voxels of the public scan.

    import cubes
    c = cubes.load('cubes/PHerc0841_z09216_y03072_x03072.zarr')
    c['scan']      uint8    the public scan, read from the volume the card names (scan=False leaves it out)
    c['winding']   float32  number of the winding at every voxel of papyrus, whole on the line of a sheet, nan in air and where the papyrus is left out
    c['mask']      uint8    0, or why the papyrus is left out (the card names the bits)
    c['pack']      uint8    pack of the voxel, 1 the largest, 0 none. Inside a pack every sheet has its own number, from one pack to the next the count may be off by one sheet or more
    c['card']      dict     scroll, volume, origin, shares, what the looks found

    cubes.load(path, low=(128, 0, 256), side=128)       a smaller cube out of it
    cubes.load(path, low=(512, 0, 1024), side=256, level=0)    the same at 2.4 um, for cubes whose card has level 2. LOW and SIDE are voxels of that level then
    cubes.packs(path, limit=.15)                        the packs with another limit on the price of a border (the ones in the file: .3)
    cubes.shift(c, 3, packs=[2])                        the cube after you have corrected a step: 3 more on every number of pack 2
    cubes.Crops(paths, side=128)                        a torch Dataset: scan, cos and sin of the number, the way the numbers rise, where they are known
    python cubes.py grow SMALL.npz ... [--to cubes]     a cube travels in a small form of about 5 MB, this writes it out as NAME.zarr (get.py does it for you). The arrays are the ones the count wrote, to the last voxel
    python cubes.py fetch FOLDER CUBE.zarr ...          keeps the scans on your disk, Crops(..., scans=FOLDER) reads them there
    python cubes.py labels CUBE.zarr ...                writes NAME.json and prints the command with which villa's voxelize_objs paints the sheets of the cube into a label volume on the voxels of the cube

Needs numpy and zarr, for the scan also: pip install fsspec aiohttp"""
from pathlib import Path

import numpy as np
import zarr


def grow(small, to='cubes'):
    """the small form of a cube written out as TO/NAME.zarr, the form of the first hundred cubes: winding, mask, pack, field and the card"""
    import json
    from numcodecs import Blosc, blosc
    z = np.load(small)
    get = lambda k, t, s: np.frombuffer(blosc.decompress(z[k].tobytes()), t).reshape(s)  # noqa: E731
    big = lambda a: a.repeat(4, 0).repeat(4, 1).repeat(4, 2)  # noqa: E731
    f = np.cumsum(get('field', np.int16, (130,) * 3), 2, dtype=np.int16).astype(np.float32) / 256
    v = (np.arange(512) + 2.5) / 4
    i, t, w = np.floor(v).astype(int), (v - np.floor(v)).astype(np.float32), f
    for a in range(3):                                                    # straight between the eight blocks round a voxel
        s = np.where(np.arange(3) == a, -1, 1)
        w = np.take(w, i, a) * (1 - t.reshape(s)) + np.take(w, i + 1, a) * t.reshape(s)
    w = np.round(w * 32) / 32
    w[np.unpackbits(get('bits', np.uint8, -1)).reshape(w.shape) == 0] = np.nan
    card = json.loads(z['card'].tobytes())
    g = zarr.open_group(str(Path(to) / f"{card['name']}.zarr"), mode='w', zarr_format=2)
    for k, a in dict(winding=w.astype(np.float16), mask=big(get('mask', np.uint8, (128,) * 3)), pack=get('pack', np.uint8, (128,) * 3), field=f[1:-1, 1:-1, 1:-1].astype(np.float16)).items():
        c = Blosc('zstd', 1, Blosc.NOSHUFFLE if k == 'winding' else Blosc.BITSHUFFLE)
        g.create_array(k, shape=a.shape, dtype=a.dtype, chunks=(128,) * 3, compressors=c, chunk_key_encoding=dict(name='v2', separator='/'), fill_value=np.nan if a.dtype.kind == 'f' else 0)[:] = a
    g.attrs.update(card)
    return card['name']


def between(f, at):
    """the field F (one value a block) at the block coordinates AT (an array for each axis): straight between the eight blocks round a place, nan where two neighbours among the eight differ by more than .75 (there the numbers break)"""
    i = [np.clip(np.floor(a).astype(int), 0, n - 2) for a, n in zip(at, f.shape)]
    out, broken = f, np.zeros([n - 1 for n in f.shape], bool)
    for a in range(3):
        s = np.ones(3, int)
        s[a] = -1
        t = (at[a] - i[a]).astype(np.float32).reshape(s)
        out = np.take(out, i[a], a) * (1 - t) + np.take(out, i[a] + 1, a) * t
        e = np.abs(np.diff(f, axis=a)) > .75
        for b in {0, 1, 2} - {a}:
            e = np.take(e, range(f.shape[b] - 1), b) | np.take(e, range(1, f.shape[b]), b)
        broken |= e
    out[broken[np.ix_(*i)]] = np.nan
    return out


def smooth(v):
    """mean of 3 voxels a side"""
    for a in range(3):
        p = np.pad(v, [(1, 1) if b == a else (0, 0) for b in range(3)], mode='symmetric')
        v = (np.take(p, range(v.shape[a]), a) + np.take(p, range(1, v.shape[a] + 1), a) + np.take(p, range(2, v.shape[a] + 2), a)) / 3
    return v


def load(path, low=(0, 0, 0), side=512, scan=True, level=None, scans=None):
    """LOW and SIDE in voxels, multiples of 4 (of 16 at level 0 of a card with level 2). SCANS: folder of `cubes.py fetch`, else the scan comes from the bucket"""
    g = zarr.open_group(str(path), mode='r')
    card = dict(g.attrs)
    s = 2 ** (card['level'] - (card['level'] if level is None else level))
    assert all(v % (4 * s) == 0 for v in (*low, side)), f'LOW and SIDE have to be multiples of {4 * s}'
    grid = np.array(g['field'].shape)
    cell = tuple(slice(v // (4 * s), (v + side) // (4 * s)) for v in low)
    big = lambda a, k: a.repeat(k, 0).repeat(k, 1).repeat(k, 2)  # noqa: E731
    out = dict(card=card, pack=big(g['pack'][cell], 4 * s))
    if scan or 'winding' not in g:
        o = [s * o + v for o, v in zip(card['origin_zyx'], low)]
        f = Path(scans or '.') / f"{card.get('name')}_{card['level'] if level is None else level}.npy"
        v = np.load(f, mmap_mode='r') if scans and f.exists() else None
        at = low if v is not None else o
        v = zarr.open_array(f"{card['volume']}/{card['level'] if level is None else level}", mode='r') if v is None else v
        out['scan'] = np.asarray(v[tuple(slice(a, a + side) for a in at)])
    if 'winding' in g and s == 1:
        fine = tuple(slice(v, v + side) for v in low)
        out.update(winding=g['winding'][fine].astype(np.float32), mask=g['mask'][fine])
        return out
    a = np.maximum([c.start - 1 for c in cell], 0)                        # one block more all round, to go straight between them
    b = np.minimum([c.stop + 1 for c in cell], grid)
    f = g['field'][tuple(slice(*t) for t in zip(a, b))].astype(np.float32)
    w = between(f, [(v + np.arange(side) + .5) / (4 * s) - .5 - t for v, t in zip(low, a)])
    if 'winding' in g:                                                    # finer than the cube: papyrus and mask are those of the voxel round it
        fine = tuple(slice(v // s, (v + side) // s) for v in low)
        out['mask'], known = big(g['mask'][fine], s), big(np.isfinite(g['winding'][fine]), s)
    else:                                                                 # a whole scroll: its papyrus is told from the scan
        out['mask'] = big(g['mask'][cell], 4)
        known = (smooth(out['scan'].astype(np.float32)) > sum(card['papyrus_level'].values()) / 2) & (out['mask'] == 0)
    w[~known] = np.nan
    out['winding'] = w
    return out


def packs(path, limit=.3, lifted=False):
    """the packs, one value a block of 4 voxels, with another LIMIT on the price. Under .3 the borders dearer than LIMIT fall away and packs grow together, over .3 (up to .6) more steps are cut. A border where the fibres of the papyrus speak against the count stays at any limit.
    Some steps cost less than .3 and are no borders, because the fibres and the weight of the papyrus both say that the count stands there (`lifted` in borders.csv). LIFTED=True cuts them too"""
    g = zarr.open_group(str(path), mode='r')
    pack, number, c = g['pack'][:].astype(int), np.round(g['field'][:].astype(np.float32)).astype(int), dict(g.attrs)['packs']
    if limit == .3 and not lifted:
        return pack
    out, new, near = pack.copy(), pack.max(), [r for r in c['near_the_limit'] if r['price'] < limit and (lifted or r['price'] >= .3)]
    for p in {r['pack_lower'] for r in near}:
        for up in sorted(r['upper'] for r in near if r['pack_lower'] == p):
            new += 1
            out[(pack == p) & (number >= up)] = new
    root = list(range(new + 1))

    def top(i):
        while root[i] != i:
            i = root[i]
        return i
    for r in c['borders']:
        if r['price'] < limit or 'fibres' in r['why'] or 'line' in r['why']:
            continue
        for k in range(3):                                                # every place where two packs touch at this step
            a, b, m, n = (np.take(x, t, k) for x in (out, number) for t in (range(127), range(1, 128)))
            t = (a > 0) & (b > 0) & (a != b) & (np.minimum(m, n) <= r['lower']) & (np.maximum(m, n) >= r['upper']) & (np.abs(m - n) == r['upper'] - r['lower'])
            u, k_ = np.unique(a[t] * 100000 + b[t], return_counts=True)
            for v in u[k_ > 5]:
                i, j = top(v // 100000), top(v % 100000)
                root[max(i, j)] = min(i, j)
    out = np.array([top(i) for i in range(new + 1)])[out]
    size = np.bincount(out.ravel(), minlength=new + 1)
    size[0] = 0
    name = np.zeros(new + 1, int)
    order = [i for i in np.argsort(-size) if size[i]]
    name[order] = np.arange(1, len(order) + 1)
    return name[out]


def shift(c, by, packs=None, above=None):
    """a cube of `load` after a step in it was corrected: BY is added to every number of PACKS, or to every number over ABOVE, or where both hold. The arrays of C stay as they are.
    There is a sheet without a number between 4 and 5: shift(c, 1, above=4.5). Pack 2 has to start three sheets higher: shift(c, 3, packs=[2])"""
    assert packs is not None or above is not None, 'say which packs, or above which number'
    w = c['winding']
    t = np.isfinite(w) if packs is None else np.isin(c['pack'], packs)
    if above is not None:
        t &= w > above
    return dict(c, winding=np.where(t, w + np.float32(by), w))


def rise(path, low=(0, 0, 0), side=512):
    """unit vectors (3, z, y, x) across the sheets, the way the numbers rise"""
    g = zarr.open_group(str(path), mode='r')
    a, b = np.maximum(np.array(low) // 4 - 2, 0), np.minimum((np.array(low) + side) // 4 + 2, g['field'].shape)
    f = g['field'][tuple(slice(*t) for t in zip(a, b))].astype(np.float32)
    d = []
    for k in range(3):
        e = np.diff(f, axis=k)
        e[np.abs(e) > .75] = np.nan                                       # a break in the numbers is no slope
        p = np.concatenate([np.take(e, [0], k), e, np.take(e, [-1], k)], k)
        d.append(np.nan_to_num(np.nanmean(np.stack([np.take(p, range(f.shape[k]), k), np.take(p, range(1, f.shape[k] + 1), k)]), 0)))
    at = [(v + np.arange(side) + .5) / 4 - .5 - t for v, t in zip(low, a)]
    d = np.stack([between(np.clip(x, -.37, .37), at) for x in d])
    return d / np.maximum(np.linalg.norm(d, axis=0), 1e-6)


class Crops:
    """crops at random, the same ones for the same SEED. An item: scan (1, z, y, x), air 0 and papyrus 1. phase (2, z, y, x), cos and sin of 2 pi times the number. rise (3, z, y, x). known (1, z, y, x), the voxels to learn from, the rest of phase and rise is 0. winding (1, z, y, x) with nan. pack (1, z, y, x).
    LEAST: share of the crop that has to have a number. Works as a torch.utils.data.Dataset, a DataLoader puts the arrays together"""

    def __init__(self, paths, side=128, items=10000, seed=0, least=.2, scans=None):
        self.paths, self.side, self.items, self.seed, self.least, self.scans = sorted(map(str, paths)), side, items, seed, least, scans

    def __len__(self):
        return self.items

    def __getitem__(self, i):
        if not 0 <= i < self.items:
            raise IndexError(i)
        r = np.random.default_rng([self.seed, i])
        while True:
            path = self.paths[r.integers(len(self.paths))]
            low = 4 * r.integers(0, (512 - self.side) // 4 + 1, 3)
            w = zarr.open_group(path, mode='r')['winding'][tuple(slice(v, v + self.side) for v in low)]
            if np.isfinite(w).mean() >= self.least:
                break
        c = load(path, low, self.side, scans=self.scans)
        k, l = np.isfinite(c['winding']), c['card']['papyrus_level']
        a = 2 * np.pi * np.where(k, c['winding'], 0)
        return dict(scan=((c['scan'].astype(np.float32) - l['air']) / (l['papyrus'] - l['air']))[None], phase=(np.stack([np.cos(a), np.sin(a)]) * k).astype(np.float32), rise=(rise(path, low, self.side) * k).astype(np.float32), known=k[None], winding=c['winding'][None], pack=c['pack'][None])


if __name__ == '__main__':
    import sys
    if sys.argv[1] == 'grow':
        a = sys.argv[2:]
        to = a[a.index('--to') + 1] if '--to' in a else 'cubes'
        for p in a[:a.index('--to')] if '--to' in a else a:
            print(grow(p, to), 'written')
    elif sys.argv[1] == 'fetch':
        for p in sys.argv[3:]:
            c = load(p)
            Path(sys.argv[2]).mkdir(parents=True, exist_ok=True)
            np.save(Path(sys.argv[2]) / f"{c['card']['name']}_{c['card']['level']}.npy", c['scan'])
            print(c['card']['name'], c['scan'].shape)
    elif sys.argv[1] == 'labels':
        import json
        for p in sys.argv[2:]:
            c = load(p, side=8, scan=False)['card']
            s = 2 ** c['level']  # the sheets lie in voxels of level 0, the middle of a voxel of level 2 is at 4 v + 1.5 there
            m = [[1 / s if i == j else 0. for j in range(3)] + [-(s - 1) / 2 / s - c['origin_zyx'][2 - i]] for i in range(3)]
            Path(c['name'] + '.json').write_text(json.dumps({'transformation_matrix': m}))
            print(f"python -m vesuvius.label_processing.voxelize_objs sheets/{c['name']} --transform {c['name']}.json --spatial-shape 512 512 512 --output_path {c['name']}_labels.zarr")
    else:
        c = load(sys.argv[1], scan='--scan' in sys.argv)
        w = c['winding']
        print(c['card']['name'], c['card']['scroll'], 'voxel', c['card']['voxel_um'], 'um, windings', np.nanmin(w), 'to', np.nanmax(w), '| papyrus with a number', round(float(np.isfinite(w).mean()), 3), 'of the cube, left out', round(float((c['mask'] > 0).mean()), 3), '| scan', c['scan'].shape if 'scan' in c else 'not read')
