"""One crop of the set as arrays, axes z y x. Labels need numpy, the scan needs: pip install "vc-delta3d[zarr]" fsspec aiohttp (Python 3.12 or newer)"""
import csv
import time
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE, N = Path(__file__).resolve().parent, 192


def heights(file):
    """every sheet as its height along the axis that crosses the sheets, one value a ray, nan where it is missing, and the rest of the file"""
    q = dict(np.load(file))
    z = q['h'][0] | q['h'][1].astype(np.uint16) << 8                      # sixteenths of a voxel, packed as differences to the neighbours, that keeps the files small
    h = np.cumsum(np.cumsum(z >> 1 ^ -(z & 1), 1, np.uint16), 2, np.uint16)
    return np.where(np.unpackbits(q['m']).reshape(-1, N, N), h / np.float32(16) - 32, np.nan), q


def labels(file):
    """phase: 0 on a sheet, rising to 1 on the sheet with the next higher number. number: the lower of the two. code: 1 trusted, 2 numbers contradict, 3 papyrus between them is not one sheet, 4 the sheet may change there, 5 smooth like the sample holder, 0 no answer"""
    (h, q), t = heights(file), np.arange(N, dtype=np.float32)
    n, phase, number, code = q['number'], np.zeros((N, N, N), np.float32), np.zeros((N, N, N), np.int16), np.zeros((N, N, N), np.uint8)
    for i, c in enumerate(q['c']):                                        # the space between sheet i and the next one
        a, b = h[i][..., None], h[i + 1][..., None]
        w = (c > 0)[..., None] & (t >= np.fmin(a, b)) & (t < np.fmax(a, b))
        f = np.divide(t - a, b - a, where=w, out=np.zeros((N, N, N), np.float32))
        phase[w], number[w], code[w] = (f if n[i + 1] > n[i] else 1 - f)[w], min(n[i], n[i + 1]), np.broadcast_to(c[..., None], w.shape)[w]
    return {k: np.moveaxis(v, 2, int(q['axis'])) for k, v in (('phase', phase), ('number', number), ('code', code))}


def meshes(file, **how):
    """every sheet of a label file as a mesh: vertices, faces, normals, flat coordinates, trust. See meshes.py"""
    import meshes
    return meshes.meshes(file, **how)


@lru_cache(8)
def volume_of(name):
    import zarr
    return zarr.open_array({r['volume']: r['url'] for r in csv.DictReader(open(HERE / 'volumes.csv'))}[name], mode='r')


def scan(volume, low, side=N):
    """the same crop of the public scan, low is z y x. On a slow line a read can run out of time, then it is asked again"""
    for wait in (2, 10, 30, 90, 0):
        try:
            return np.asarray(volume_of(volume)[tuple(slice(int(v), int(v) + side) for v in low)])
        except Exception as e:
            if not wait or isinstance(e, KeyError):
                raise
            time.sleep(wait)
