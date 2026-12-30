"""score.py CUBE.zarr PREDICTION [--none VALUE] [--ids] [--pairs 200000] [--json OUT]: how well a winding net counts one cube.

PREDICTION: a .npy file or a zarr array of 512^3, z y x, the voxels of the cube. A number for every voxel, whole or continuous (the phase with its count). nan, or VALUE with --none, where the net has no answer.
Its zero and its sense are free: one constant for every pack of the cube is taken out and the sense that fits better is taken. With --ids the numbers are names of sheets without an order, then only the first two tests are asked.

    along   two places on one winding, 32 64 128 256 voxels apart, joined by papyrus with a number: do both get the same number (within half a winding, the same name with --ids). What is missing to 100 are sheets the net changes on the way
    across  a place and the next winding right behind it: is the number one higher. 'none' in between is two sheets under one number, 'more' a sheet too many
    right   share of all numbered papyrus that has the right winding after the constant is taken out, over the whole cube
    answer  share of the numbered papyrus where the net says anything at all. The three tests above are asked only there

    python score.py --control CUBE.zarr     the same tests on the labels themselves (has to give 100), on the labels with one jump built in, on a plane laid through the numbers, on noise. Look at it before you trust a score.
                                    It also prints the largest step between two neighbouring voxels that both carry a number: under .25 in every cube, where the numbers break the papyrus is left out

What it cannot see: papyrus we have left out (the hard places), our own mistakes (the README counts them), how a number runs inside a sheet (anything within half a winding is right), numbers from one pack to another, where our own count may be off by a sheet or more. A net that has learned from a cube cannot be scored on it.
The numbers were made out of the answers of winding surface model v3. So a net that repeats v3 scores best here, and a high score does not say that the count is right.
Needs numpy, scipy and zarr"""
import argparse
import json

import numpy as np
import zarr
from scipy import ndimage as nd


def truth(path):
    g = zarr.open_group(str(path), mode='r')
    w = g['winding'][:].astype(np.float32)
    f, pack = g['field'][:].astype(np.float32), g['pack'][:]
    ok = np.isfinite(w).reshape(128, 4, 128, 4, 128, 4).mean((1, 3, 5)) > .5
    num, piece, k = np.round(f).astype(int), np.zeros((128,) * 3, np.int32), 0
    for n in np.unique(num[ok]):                                          # pieces of one winding that hang together
        l, c = nd.label(ok & (num == n), np.ones((3, 3, 3)))
        piece[l > 0] = l[l > 0] + k
        k += c
    return w, f, pack, piece


def step(w):
    """largest difference between two neighbouring voxels that both carry a number"""
    return max(float(np.nanmax(np.abs(np.diff(w, axis=a)))) for a in range(3))


def places(w, n, r, near=None):
    """N random places with a number, NEAR a whole one"""
    out = []
    while sum(len(p) for p in out) < n:
        p = r.integers(8, 504, (4 * n, 3))
        v = w[tuple(p.T)]
        ok = np.isfinite(v)
        if near:
            ok &= np.abs(v - np.round(v)) < near
        out.append(p[ok])
    return np.concatenate(out)[:n]


def questions(T, n, seed=1):
    """the pairs of places, the same for every net"""
    w, f, pack, piece = T
    r, Q = np.random.default_rng(seed), {}
    for far in (32, 64, 128, 256):
        a = places(w, n, r, .2)
        k = piece[tuple((a // 4).T)]
        b, got = np.zeros_like(a), np.zeros(len(a), bool)
        for _ in range(60):
            u = r.normal(size=a.shape)
            q = np.round(a + far * u / np.linalg.norm(u, axis=1, keepdims=True)).astype(int)
            ok = ~got & (k > 0) & ((q >= 8) & (q < 504)).all(1)
            i = np.flatnonzero(ok)
            v = w[tuple(q[i].T)]
            i = i[(piece[tuple((q[i] // 4).T)] == k[i]) & (np.abs(v - np.round(v)) < .2) & (np.round(v) == np.round(w[tuple(a[i].T)]))]
            b[i], got[i] = q[i], True
        Q[f'along {far}'] = (a[got], b[got])
    a = places(w, n, r, .2)
    d = np.stack(np.gradient(nd.gaussian_filter(f, 1.)))
    d /= np.maximum(np.linalg.norm(d, axis=0), 1e-6)
    q, goal, got, b = a.astype(float), np.round(w[tuple(a.T)]) + 1, np.zeros(len(a), bool), np.zeros_like(a)
    for _ in range(80):
        q += .5 * d[(slice(None), *np.clip(q // 4, 0, 127).astype(int).T)].T
        i = np.round(q).astype(int)
        on = ~got & ((i >= 0) & (i < 512)).all(1)
        v = np.where(on, w[tuple(np.clip(i, 0, 511).T)], np.nan)
        hit = on & (np.abs(v - goal) < .2) & (pack[tuple((np.clip(i, 0, 511) // 4).T)] == pack[tuple((a // 4).T)]) & (pack[tuple((a // 4).T)] > 0)
        b[hit], got[hit] = i[hit], True
    Q['across'] = (a[got], b[got])
    Q['right'] = (places(w, n, r), None)
    return Q


def score(P, T, Q, ids=False):
    w, pack = T[0], T[2]
    at = lambda p: P[tuple(p.T)].astype(np.float64)  # noqa: E731
    R = {}
    a, b = Q['across']
    x = at(b) - at(a)
    x = x[np.isfinite(x)]
    s = 1 if ids or not len(x) or (x > .5).sum() >= (x < -.5).sum() else -1
    for k in Q:
        if k.startswith('along'):
            d = at(Q[k][1]) - at(Q[k][0])
            d = d[np.isfinite(d)]
            R[k] = float(((d == 0) if ids else np.abs(d) < .5).mean()) if len(d) else None
    n = np.round(s * x)
    R['across'] = float(((x != 0) if ids else (n == 1)).mean()) if len(x) else None
    p = Q['right'][0]
    v = at(p)
    R['answer'] = float(np.isfinite(v).mean())
    if not ids and len(x):
        R |= dict(across_none=float((n == 0).mean()), across_more=float((n > 1).mean()), across_back=float((n < 0).mean()))
        e, k = s * v - w[tuple(p.T)], pack[tuple((p // 4).T)]
        ok = np.isfinite(e) & (k > 0)
        for u in np.unique(k[ok]):
            i = ok & (k == u)
            h = np.round(e[i])
            c = np.bincount((h - h.min()).astype(int)).argmax() + h.min()  # the constant most of the pack agrees on
            e[i] -= np.median(e[i][np.abs(e[i] - c) < .75])
        R['right'] = float((np.abs(e[ok]) < .5).mean()) if ok.any() else None
    return {k: None if v is None else round(100 * v, 2) for k, v in R.items()}


def controls(T, Q):
    w = T[0]
    r = np.random.default_rng(2)
    g = np.stack(np.meshgrid(*[np.arange(512, dtype=np.float32)] * 3, indexing='ij'))
    p = places(w, 50000, r)
    A = np.c_[p, np.ones(len(p))]
    c = np.linalg.lstsq(A, w[tuple(p.T)], rcond=None)[0]
    plane = np.tensordot(c[:3].astype(np.float32), g, 1) + np.float32(c[3])
    half = np.nanmedian(w)
    flat = np.abs(c[:3]).argmin()                                         # a jump: beyond the middle of the cube all windings above the middle one are counted one higher
    jump = w + ((g[flat] > 256) & (w > half))
    noise = nd.zoom(r.normal(size=(17, 17, 17)).astype(np.float32), 512 / 17, order=1)[:512, :512, :512]
    return {'the labels themselves': w, 'one jump built in': jump, 'the numbers run the other way, from another zero': 7 - w, 'a plane laid through the numbers': plane, 'labels plus smooth noise of half a winding': w + .5 * noise / noise.std(), 'white noise': r.normal(size=w.shape).astype(np.float32) * 10}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cube'), ap.add_argument('prediction', nargs='?'), ap.add_argument('--none', type=float), ap.add_argument('--ids', action='store_true'), ap.add_argument('--pairs', type=int, default=200000), ap.add_argument('--json'), ap.add_argument('--control', action='store_true')
    a = ap.parse_args()
    T = truth(a.cube)
    Q = questions(T, a.pairs)
    print('questions', {k: len(v[0]) for k, v in Q.items()})
    if a.control:
        most = step(T[0])
        print(f'largest step between two neighbouring voxels with a number {most:.2f}', '(under .25, as it has to be)' if most < .25 else 'IS TOO LARGE, the numbers jump inside the papyrus')
        R = {k: score(p, T, Q) for k, p in controls(T, Q).items()}
        for k, v in R.items():
            print(f'{k:50s}', ' '.join(f'{x} {y}' for x, y in v.items()))
    else:
        P = np.load(a.prediction, mmap_mode='r') if a.prediction.endswith('.npy') else zarr.open_array(a.prediction, mode='r')[:]
        assert P.shape == (512,) * 3, f'{P.shape}, 512 x 512 x 512 is expected'
        P = np.array(P, np.float32)
        if a.none is not None:
            P[P == a.none] = np.nan
        R = score(P, T, Q, a.ids)
        print(' '.join(f'{x} {y}' for x, y in R.items()))
    if a.json:
        json.dump(R, open(a.json, 'w'), indent=1)
