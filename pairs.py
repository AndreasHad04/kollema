"""pairs.py: the table of pairs, drawn from the label files alone. python pairs.py LABELS OUT.csv.gz [--each 40] [--walks 100] [--part PHerc0125 ...]
apart 1: two points on two sheets that touch, one over the other (4 to 20 voxels between them, the papyrus between them weighs one sheet, code 1).
apart 0: two points of one sheet. They come from a walk: it starts at a trusted place, at random, and goes straight ahead over the sheet in steps of 2 voxels. The direction is laid into the sheet at every step, so the line is a shortest way.
Where the sheet leaves its crop the walk goes on in the next one, on the sheet that passes the same place. It ends where the label is not trusted, has a hole, or where no sheet goes on. So every step between the two points lies in a trusted place.
near: both points in one crop. far: the second point in another crop, where the sheet can have another number. Both at random from all steps of the walk after the first 60 voxels of way.
straight_voxels is the straight line between the points, along_voxels and along_mm the length of the walk"""
import argparse
import csv
import gzip
from collections import OrderedDict, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import sheets

HERE, N, STEP, FIT, MOST = Path(__file__).resolve().parent, 192, 2., 1.5, 6000
G = {}                                                                      # what a process keeps between two groups of crops


class Crops:
    """the crops of one part, read when a walk comes in, the last ones stay in memory"""

    def __init__(self, folder, keep=48):
        self.files, self.keep, self.held = {}, keep, OrderedDict()
        for f in folder.glob('*_z*_y*_x*.npz'):
            z, y, x = (int(v[1:]) for v in f.stem.split('_')[-3:])
            self.files[z // N, y // N, x // N] = f

    def __getitem__(self, k):
        if k in self.held:
            self.held.move_to_end(k)
            return self.held[k]
        h, q = sheets.heights(self.files[k])
        ok, ax = q['c'] == 1, int(q['axis'])
        sure = (np.pad(ok, ((1, 0), (0, 0), (0, 0))) | np.pad(ok, ((0, 1), (0, 0), (0, 0)))) & np.isfinite(h)
        g = np.isfinite(h)
        a, b = (np.where(w, v, 0).reshape(len(h), 48, 4, 48, 4).sum((2, 4)) for v, w in ((h, g), (g, g)))      # slopes from the mean height of 4 x 4 voxels, smoothed over three of them
        for i in (1, 2):
            a, b = (m + np.roll(m, 1, i) * E[i] + np.roll(m, -1, i) * np.flip(E[i], i) for m in (a, b))
        with np.errstate(invalid='ignore', divide='ignore'):
            m = np.where(b > 0, a / b, np.nan)
        s = [np.nan_to_num(np.gradient(m, 4., axis=i)) for i in (1, 2)]
        self.held[k] = c = dict(h=h, ok=ok, sure=sure, slope=s, number=q['number'].astype(int), axis=ax, low=np.array(k) * N, side=[i for i in (0, 1, 2) if i != ax])
        if len(self.held) > self.keep:
            self.held.popitem(last=False)
        return c


E = {1: np.r_[0., np.ones(47)][None, :, None], 2: np.r_[0., np.ones(47)][None, None]}


def height(h, i, u, v):
    """height between the four nodes around a place, nan beside a hole"""
    u, v = np.clip(u, 0, N - 1), np.clip(v, 0, N - 1)
    a, b = np.minimum(u.astype(int), N - 2), np.minimum(v.astype(int), N - 2)
    s, t = u - a, v - b
    return (h[i, a, b] * (1 - t) + h[i, a, b + 1] * t) * (1 - s) + (h[i, a + 1, b] * (1 - t) + h[i, a + 1, b + 1] * t) * s


def slopes(c, i, u, v):
    a, b = (np.clip(np.rint((w - 1.5) / 4).astype(int), 0, 47) for w in (u, v))
    return c['slope'][0][i, a, b], c['slope'][1][i, a, b]


def level(c, i, u, v, t):
    """direction t laid into the sheet at a place, length 1"""
    hu, hv = slopes(c, i, u, v)
    n = np.zeros((len(i), 3))
    n[:, c['side'][0]], n[:, c['side'][1]], n[:, c['axis']] = -hu, -hv, 1
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    t = t - (t * n).sum(1, keepdims=True) * n
    return t / np.linalg.norm(t, axis=1, keepdims=True), n


def enter(c, p):
    """the sheet of a crop that passes a place of the scan, -1 when none does within FIT voxels or a second one lies as near"""
    q = p - c['low']
    u, v = (np.clip(q[:, i], 0, N - 1) for i in c['side'])
    a, b = np.rint(u).astype(int), np.rint(v).astype(int)
    d = np.abs(c['h'][:, a, b] - q[:, c['axis']])
    hu, hv = c['slope'][0][:, a // 4, b // 4], c['slope'][1][:, a // 4, b // 4]
    d = np.where(np.isfinite(d), d / np.sqrt(1 + hu ** 2 + hv ** 2), 99.)
    i = d.argmin(0)
    best = d[i, np.arange(len(p))]
    d[i, np.arange(len(p))] = 99
    return np.where((best < FIT) & (d.min(0) > 2 * FIT), i, -1)


def walks(crops, start, n, rng):
    """n walks from one crop. Rows: near or far, both numbers, both places (z y x), straight line, length of the walk"""
    c = crops[start]
    inside = c['sure'] & (c['h'] >= 0) & (c['h'] < N)
    at = np.flatnonzero(inside)
    if not len(at):
        return []
    i, u, v = (w for w in np.unravel_index(rng.choice(at, n), inside.shape))
    p = np.zeros((n, 3))
    p[:, c['side'][0]], p[:, c['side'][1]], p[:, c['axis']] = u, v, c['h'][i, u, v]
    p += c['low']
    t = level(c, i, u.astype(float), v.astype(float), rng.normal(size=(n, 3)))[0]
    first, number, went = p.copy(), c['number'][i], np.zeros(n)
    seen = np.zeros((2, n), int)                                           # steps so far that a near and a far place could be drawn from
    pick, pick_n, pick_w = np.zeros((2, n, 3)), np.zeros((2, n), int), np.zeros((2, n))
    wait = {start: np.arange(n)}
    sheet, home = i.copy(), True
    while wait:
        k = max(wait, key=lambda w: (w in crops.held, len(wait[w])))
        w = wait.pop(k)
        c = crops[k]
        if not home:
            sheet[w] = enter(c, p[w])
            w = w[sheet[w] >= 0]
        ax, (s0, s1), low, out = c['axis'], c['side'], c['low'], []
        while len(w):
            q = p[w] - low
            on = c['sure'][sheet[w], np.clip(np.rint(q[:, s0]).astype(int), 0, N - 1), np.clip(np.rint(q[:, s1]).astype(int), 0, N - 1)] & (went[w] < MOST)
            w = w[on]
            if not len(w):
                break
            m = w[went[w] >= 60]
            for j, m in ((0, m if home else m[:0]), (1, m if k != start else m[:0])):
                seen[j, m] += 1
                g = m[rng.random(len(m)) * seen[j, m] < 1]
                pick[j, g], pick_n[j, g], pick_w[j, g] = p[g], c['number'][sheet[g]], went[g]
            q, a = p[w] - low, sheet[w]
            t[w], _ = level(c, a, q[:, s0], q[:, s1], t[w])
            z = q + STEP * t[w]
            hu, hv = slopes(c, a, z[:, s0], z[:, s1])
            r = (z[:, ax] - height(c['h'], a, z[:, s0], z[:, s1])) / (1 + hu ** 2 + hv ** 2)
            ok = np.isfinite(r)
            z[ok, s0] += (r * hu)[ok]
            z[ok, s1] += (r * hv)[ok]
            z[:, ax] = height(c['h'], a, z[:, s0], z[:, s1])
            ok &= np.isfinite(z[:, ax])
            w, z, q = w[ok], z[ok], q[ok]
            went[w] += np.linalg.norm(z - q, axis=1)
            p[w] = z + low
            gone = ((z < 0) | (z >= N)).any(1)
            out.append(w[gone])
            w = w[~gone]
        w, home = np.concatenate(out) if out else np.zeros(0, int), False
        K = np.floor(p[w] / N).astype(int)
        for key in sorted({tuple(int(v) for v in e) for e in K}):
            if key in crops.files:
                wait[key] = np.concatenate([wait.get(key, np.zeros(0, int)), w[(K == key).all(1)]])
    return [('near' if j == 0 else 'far', int(number[m]), int(pick_n[j, m]), *first[m], *pick[j, m], float(np.linalg.norm(pick[j, m] - first[m])), float(pick_w[j, m])) for j in (0, 1) for m in np.flatnonzero(seen[j] > 0)]


def touching(c, n, rng):
    """n places at random where two sheets touch: rows as from walks()"""
    h = c['h']
    with np.errstate(invalid='ignore'):
        d = h[1:] - h[:-1]
        i, u, v = np.nonzero(c['ok'] & (d >= 4) & (d <= 20) & (h[:-1] >= 0) & (h[1:] < N))
    if not len(i):
        return []
    w = rng.integers(len(i), size=n)
    i, u, v = i[w], u[w], v[w]
    a, b = np.zeros((2, n, 3))
    for p, j in ((a, i), (b, i + 1)):
        p[:, c['side'][0]], p[:, c['side'][1]], p[:, c['axis']] = u, v, h[j, u, v]
        p += c['low']
    return [('near', int(c['number'][j]), int(c['number'][j + 1]), *x, *y, float(np.linalg.norm(x - y)), None) for j, x, y in zip(i, a, b)]


def group(job):
    folder, keys, n, each = job
    if G.get('folder') != folder:
        G.update(folder=folder, crops=Crops(folder))
    G['crops'].held.clear()                                                 # the order in which a walk visits crops depends on what is in memory, so every group starts empty and gives the same rows in any process
    out = []
    for k in keys:
        rng = np.random.default_rng([*k, 12])
        R = walks(G['crops'], k, n, rng)
        near = [r for r in R if r[0] == 'near'][:each]
        out.append((G['crops'].files[k].stem, touching(G['crops'][k], each, rng) + near + [r for r in R if r[0] == 'far']))
    return folder.name, out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('labels', type=Path), ap.add_argument('out', type=Path), ap.add_argument('--each', type=int, default=40), ap.add_argument('--walks', type=int, default=100), ap.add_argument('--part', nargs='*'), ap.add_argument('--procs', type=int, default=8)
    a = ap.parse_args()
    jobs, total = [], defaultdict(int)
    for d in sorted(p for p in a.labels.iterdir() if p.is_dir() and (not a.part or p.name in a.part)):
        blocks = defaultdict(list)                                          # 4 x 4 x 4 crops together, so that a walk finds its neighbours in memory
        for k in sorted(Crops(d).files):
            blocks[tuple(v // 4 for v in k)].append(k)
        jobs += [(d, blocks[b], a.walks, a.each) for b in sorted(blocks)]
    assert jobs, f'no label files in {a.labels}, one folder a part is expected'
    um = {r['volume']: float(r['voxel_um']) for r in csv.DictReader(open(HERE / 'volumes.csv'))}
    with Pool(a.procs) as p, gzip.open(a.out, 'wt', newline='', compresslevel=6) as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('part kind apart number_a number_b za ya xa zb yb xb straight_voxels along_mm along_voxels'.split())
        for part, R in p.imap(group, jobs):
            for name, rows in R:
                for kind, m, n, *x, d, way in rows:
                    w.writerow([part, kind, int(way is None), m, n, *(round(float(v), 1) for v in x), round(d, 1), *(('', '') if way is None else (round(way * um[name.split('_z')[0]] / 1000, 3), round(way, 1)))])
                    total[part, kind, int(way is None)] += 1
    for k, v in sorted(total.items()):
        print(*k, v)
    print('pairs', sum(total.values()), 'two sheets', sum(v for k, v in total.items() if k[2]), 'one sheet', sum(v for k, v in total.items() if not k[2]))


if __name__ == '__main__':
    main()
