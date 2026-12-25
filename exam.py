"""exam.py: does a surface model keep two touching sheets apart and one sheet together? For any model, on three objects, on surfaces that others made.

    python exam.py my_model.py              my_model.py has predict(scan) with scan uint8 (128, 128, 128), axes z y x. It gives back an array of the same shape, 0 to 1, high on the sheet
    python exam.py my_model.py --pad 32     predict gets 192 voxels a side and gives back 192, the middle 128 count
    python exam.py                          no model: the grey of the scan itself, has to land at chance
    python exam.py my_model.py --all-pairs  counts the pairs with a point in the air too, see below
    python exam.py my_model.py --others     prints the nets of EXAM.md below yours, to check an installation. They are no ranking
    python exam.py --check-pairs            finds out again from the scan which pairs have both points on papyrus, and compares with the files

A pair hangs together at a level when both points lie in one connected piece of the band at that level (26 neighbours). apart90 is the share of two-sheet pairs that are apart where 90 of 100 one-sheet pairs still hang together.
The surfaces of others run through the air in places, so a pair counts only when the scan shows papyrus at both of its points. One rule for every object, from the scan alone, no model has a say: the scan is smoothed (gauss of 1 voxel),
its level between air and papyrus is Otsu's threshold over all windows of the object (masked voxels, value 0, left out), and within 2.5 voxels of both points something has to be brighter than that level.
The files in exam/ hold the level (middle) and which pairs count (one_on, two_on), the same ones for every model.
The scan crops are read from the public bucket once and kept in --cache. For PHerc1756p the exam holds no coordinates, only node numbers (sheet, row, column) in the surfaces that Qual published. They are read once
from his public address (119 MB) and checked by their hashes. If the address does not answer or a file has changed, that third is left out and the script says so. Needs numpy, scipy, tifffile and what sheets.py needs for the scan"""
import argparse
import asyncio
import hashlib
import http.client
import importlib.util
import io
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path

import aiohttp
import numpy as np
import tifffile
from scipy import ndimage as nd
from scipy.stats import rankdata

import sheets

HERE, N = Path(__file__).resolve().parent, 128
LEVELS = np.r_[.004, .01, .02, .035, .05, .075, np.arange(.1, .96, .05), .97, .985]
BALL = np.stack(np.meshgrid(*[np.arange(-2, 3)] * 3, indexing='ij'), -1).reshape(-1, 3)
BALL = BALL[(BALL ** 2).sum(1) <= 6]


def strength(job):
    """the highest level at which the two points of every pair hang together, each point moved to the strongest voxel within 2.5 voxels"""
    band, pairs = job
    band = band.astype(np.float32)
    v = np.clip(np.rint(pairs).astype(int), 2, N - 3)[:, :, None] + BALL
    g = band[v[..., 0], v[..., 1], v[..., 2]].argmax(-1)
    v = np.take_along_axis(v, g[..., None, None], 2)[:, :, 0]
    s = np.zeros(len(v))
    for t in LEVELS:
        m = nd.label(band >= t, np.ones((3, 3, 3)))[0]
        a, b = m[tuple(v[:, 0].T)], m[tuple(v[:, 1].T)]
        s[(a == b) & (a > 0)] = t
    return s


def smooth(ct):
    return nd.gaussian_filter(ct.astype(np.float32), 1)


def middle(windows):
    """the grey level between air and papyrus: Otsu's threshold over all windows of an object, smoothed, masked voxels left out"""
    h = np.zeros(256)
    for ct in windows:
        h += np.bincount(np.rint(smooth(ct)[ct > 0]).astype(int).clip(0, 255), minlength=256)
    w, u = np.cumsum(h / h.sum()), np.cumsum(h / h.sum() * np.arange(256))
    with np.errstate(divide='ignore', invalid='ignore'):
        return int(np.nanargmax((u[-1] * w - u) ** 2 / (w * (1 - w))))


def on_papyrus(ct, pairs, level):
    """does the scan show papyrus within 2.5 voxels of both points"""
    v = np.clip(np.rint(pairs).astype(int), 2, N - 3)[:, :, None] + BALL
    return (smooth(ct)[v[..., 0], v[..., 1], v[..., 2]].max(-1) > level).all(1)


def numbers(one, two):
    L = LEVELS - 1e-6                                                     # strengths are levels, their last digit differs from machine to machine
    together, apart = np.array([(one >= t).mean() for t in L]), np.array([(two < t).mean() for t in L])
    k = rankdata(np.concatenate([one, two]))
    out = dict(auc=(k[:len(one)].sum() - len(one) * (len(one) + 1) / 2) / (len(one) * len(two)))
    if together[0] < .9:                                                 # never holds 90 of 100 together: marked down in proportion
        out['apart90'] = apart[0] * together[0] / .9
    else:
        i = int(np.flatnonzero(together >= .9)[-1])
        out['apart90'] = apart[i] if i + 1 == len(LEVELS) else apart[i] + (together[i] - .9) / max(together[i] - together[i + 1], 1e-9) * (apart[i + 1] - apart[i])
    h = int(np.abs(LEVELS - .5).argmin())
    return {k: round(float(v), 4) for k, v in dict(out, together50=together[h], apart50=apart[h], reached=together[0]).items()}


def places(q, cache):
    """z y x of the pairs in their windows. An object with node numbers is looked up in the files of the author"""
    if 'one' in q:
        return q['one'], q['two']
    url, files, room, lost = str(q['url']), [str(f) for f in q['files']], cache / 'surfaces', []
    room.mkdir(parents=True, exist_ok=True)

    def read(f):
        p = room / f.replace('/', '_')
        for wait in (0, 3, 10, 30):
            if p.exists() or lost:
                break
            time.sleep(wait)
            try:
                p.with_suffix('.part').write_bytes(urllib.request.urlopen(url + f, timeout=60).read())
                p.with_suffix('.part').rename(p)
            except (OSError, http.client.HTTPException) as e:
                print(f'{url + f}: {type(e).__name__}', flush=True)
        b = p.read_bytes() if p.exists() else b''
        if hashlib.sha256(b).hexdigest() != q['sha256'][files.index(f)]:
            lost.append(f)
            p.unlink(missing_ok=True)
            raise LookupError(f'{url + f} ' + ('is not the file any more that the exam was made with' if b else 'does not answer'))
        return tifffile.imread(io.BytesIO(b))
    R = [read(files[0])]
    with ThreadPoolExecutor(6) as t:
        R += list(t.map(read, files[1:]))
    out = [np.zeros(q[k + '_node'].shape, np.float32) for k in ('one', 'two')]
    for i in range(0, len(R), 3):                                         # z y x of one sheet, moved into the frame of the scan
        v = np.stack([s * r + m for r, (s, m) in zip(R[i:i + 3], q['move'])], -1)
        for k, p in zip(('one', 'two'), out):
            n = q[k + '_node']
            w = n[..., 0] == q['sheet'][i // 3]
            p[w] = v[n[w][:, 1], n[w][:, 2]]
    return [p - q['low'][q[k + '_window']][:, None] for k, p in zip(('one', 'two'), out)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('model', nargs='?'), ap.add_argument('--pad', type=int, default=0), ap.add_argument('--cache', type=Path, default=HERE / 'cache'), ap.add_argument('--procs', type=int, default=8)
    ap.add_argument('--objects', nargs='+', default=['PHerc0139', 'PHerc0172', 'PHerc1756p']), ap.add_argument('--windows', type=int, default=160), ap.add_argument('--all-pairs', action='store_true'), ap.add_argument('--check-pairs', action='store_true'), ap.add_argument('--others', action='store_true'), ap.add_argument('--name', default='your model')
    a = ap.parse_args()
    if a.model:
        s = importlib.util.spec_from_file_location('model', a.model)
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        predict = m.predict
    else:
        predict = lambda ct: nd.gaussian_filter(ct.astype(np.float32), .7) / 255  # noqa: E731
    table = json.loads((HERE / 'exam_reference.json').read_text()) if a.others else {}
    side, mine = N + 2 * a.pad, {}
    for o in a.objects:
        q = dict(np.load(HERE / 'exam' / f'{o}.npz'))
        try:
            one, two = places(q, a.cache)
        except LookupError as e:
            print(f'{o} is left out: {e}', flush=True)
            continue
        room = a.cache / f'{o}_{side}'
        room.mkdir(parents=True, exist_ok=True)

        def crop(w):
            f = room / f'{w:03d}.npy'
            for wait in (0, 2, 5, 15, 40):
                if f.exists():
                    break
                try:                                                      # the bucket drops a connection now and then
                    time.sleep(wait)
                    np.save(f.with_suffix('.part.npy'), sheets.scan(o, q['low'][w] - a.pad, side))
                    f.with_suffix('.part.npy').rename(f)
                except (OSError, asyncio.TimeoutError, aiohttp.ClientError) as e:
                    print(f'{o} {w}: {type(e).__name__}, once more', flush=True)
            return np.load(f)
        W = range(min(a.windows, len(q['low'])))
        with ThreadPoolExecutor(4) as t:
            list(t.map(crop, W))
        if a.check_pairs:
            assert not a.pad and len(W) == len(q['low']), 'the level needs all windows, without --pad'
            level = middle(crop(w) for w in W)
            on = [np.concatenate([on_papyrus(crop(w), p[k == w], level) for w in W]) for p, k in ((one, q['one_window']), (two, q['two_window']))]
            was = [np.concatenate([m[k == w] for w in W]) for m, k in ((q['one_on'], q['one_window']), (q['two_on'], q['two_window']))]
            print(f"{o}: level {level}, in the file {q['middle']}. Pairs that count: on one sheet {on[0].sum()} of {len(one)}, on two that touch {on[1].sum()} of {len(two)}, otherwise than in the file {sum((a != b).sum() for a, b in zip(on, was))}", flush=True)
            continue
        J, on, part = [], [], slice(a.pad, a.pad + N)
        for w in W:
            band = np.asarray(predict(crop(w)), np.float32)
            assert band.shape == (side,) * 3, f'predict gave {band.shape}, not {(side,) * 3}'
            band = band[part, part, part].astype(np.float16)
            for pairs, k, counts in ((one, q['one_window'], q['one_on']), (two, q['two_window'], q['two_on'])):
                J.append((band, pairs[k == w])), on.append(counts[k == w])
        with Pool(a.procs) as p:
            R = p.map(strength, J, chunksize=1)
        every = numbers(np.concatenate(R[::2]), np.concatenate(R[1::2]))
        R = [s[k] for s, k in zip(R, on)]
        mine[o] = numbers(np.concatenate(R[::2]), np.concatenate(R[1::2])) | {'all_pairs': every['apart90']}
    if a.check_pairs:
        return
    table[a.name if a.model else 'the grey of the scan itself, no model'] = mine
    wide, key = max(map(len, [*table, 'touching sheets kept apart, of 100'])) + 1, 'all_pairs' if a.all_pairs else 'apart90'
    print(f"{'touching sheets kept apart, of 100':{wide}s}" + ''.join(f'{o:>12s}' for o in a.objects) + ('' if a.all_pairs else '   together and apart at 0.5'))
    for k, r in [(k, table[k]) for k in sorted(table, key=lambda k: (table[k] is not mine, k.lower()))]:
        print(f'{k:{wide}s}' + ''.join(f"{100 * r[o][key]:12.1f}" if o in r else f"{'':12s}" for o in a.objects) + ('' if a.all_pairs else '   ' + ', '.join(f"{100 * r[o]['together50']:.0f} {100 * r[o]['apart50']:.0f}" for o in a.objects if o in r)))
    (HERE / 'exam_last.json').write_text(json.dumps(mine, indent=1))


if __name__ == '__main__':
    main()
