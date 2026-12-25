"""meshes.py: every sheet of a label file as a mesh, made on your machine from the labels, so there is nothing more to download.

    import sheets
    for m in sheets.meshes("labels/PHerc0125/PHerc0125_z10752_y04800_x05184.npz"):
        m["number"], m["xyz"], m["faces"], m["normals"], m["flat"], m["code"]

    python meshes.py labels my_meshes --part PHerc0125           one npz file a crop with all its sheets
    python meshes.py labels my_atlas --part PHerc0125 --atlas    tables in the columns of ATLAS-30K, for programs written for that set: trusted places, pieces of 1,000 triangles or more (pip install pyarrow)
    python meshes.py labels my_segments --part PHerc0125 --tifxyz    one folder a sheet, opens in VC3D

One entry is one unbroken piece of one sheet inside the crop, on a grid with a vertex every 2 voxels. Where the label has a hole the mesh has it too.
number   the number of the sheet
grid     x y z of every vertex in voxels of the scan, (rows, columns, 3), nan where there is none. They lie where the phase of the label is whole
bits     faces of every cell of the grid: with a b on top and c d below, 1 is (a, c, b), 2 is (b, c, d), 3 both
xyz, faces, normals, flat, code   the same as lists: vertices, triangles, unit normals (they point to the sheet with the next higher number), place on the unrolled piece in voxels (x to the right, y down and with z of the scan,
         seen from the side the normals point to), and for every vertex the trust of the space towards the lower and towards the higher number (codes of the label, 1 is trusted)
area     cm2. stretch   for every triangle how much a length changes at most between scan and unrolled piece, .01 is one percent
Needs numpy and scipy"""
import argparse
import csv
import json
import uuid
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.sparse.linalg import splu

import sheets

HERE, N = Path(__file__).resolve().parent, 192
SCAN = {r['volume']: (float(r['voxel_um']), r['url']) for r in csv.DictReader(open(HERE / 'volumes.csv'))}


def unroll(P, F, turns=10):
    """flat coordinates of a mesh, as rigid as possible (Liu and others 2008): every triangle keeps its shape and may only turn, solved in turns. A sheet of papyrus bends but does not stretch, so little is lost"""
    A, B, C = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
    e, f = B - A, C - A
    l = np.linalg.norm(e, axis=1)
    x = (f * e).sum(1) / l
    y = np.linalg.norm(np.cross(e, f), axis=1) / l
    T = np.stack([np.zeros((len(F), 2)), np.stack([l, np.zeros(len(F))], 1), np.stack([x, y], 1)], 1)      # every triangle laid flat by itself
    E = T[:, [1, 2, 0]] - T[:, [2, 0, 1]]                                 # the side across from every corner
    I, J = F[:, [1, 2, 0]], F[:, [2, 0, 1]]
    a, b = T[:, [1, 2, 0]] - T, T[:, [2, 0, 1]] - T
    w = ((a * b).sum(2) / np.maximum(np.abs(a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]), 1e-9) / 2).clip(.02, 20)      # half the cotangent of the corner
    n = len(P)
    L = coo_matrix((np.concatenate([w.ravel()] * 2 + [-w.ravel()] * 2), (np.concatenate([I.ravel(), J.ravel(), I.ravel(), J.ravel()]), np.concatenate([I.ravel(), J.ravel(), J.ravel(), I.ravel()]))), (n, n)).tocsc()
    L[0, 0] += 1
    solve = splu(L, permc_spec='MMD_AT_PLUS_A', options=dict(SymmetricMode=True)).solve
    m = P - P.mean(0)
    t = np.linalg.eigh(m.T @ m)[1][:, [2, 1]]
    N_ = np.cross(e, f).sum(0)
    if np.cross(t[:, 0], t[:, 1]) @ N_ < 0:
        t[:, 1] *= -1
    U = m @ t
    for _ in range(turns):
        D = U[I] - U[J]
        c, s = (w[..., None] * E * D).sum((1, 2)), (w * (E[..., 0] * D[..., 1] - E[..., 1] * D[..., 0])).sum(1)
        r = np.maximum(np.hypot(c, s), 1e-12)
        c, s = (c / r)[:, None], (s / r)[:, None]
        q = w[..., None] * np.stack([c * E[..., 0] - s * E[..., 1], s * E[..., 0] + c * E[..., 1]], -1)
        b = np.stack([np.bincount(I.ravel(), q[..., k].ravel(), n) - np.bincount(J.ravel(), q[..., k].ravel(), n) for k in (0, 1)], 1)
        U = solve(b)
    a, b = U[F[:, 1]] - U[F[:, 0]], U[F[:, 2]] - U[F[:, 0]]
    M = np.stack([a / l[:, None], (b - a * (x / l)[:, None]) / y[:, None]], -1)      # how the triangle was changed
    k, d = (M ** 2).sum((1, 2)), M[:, 0, 0] * M[:, 1, 1] - M[:, 0, 1] * M[:, 1, 0]
    g = np.sqrt(np.maximum(k * k - 4 * d * d, 0))
    return U, np.maximum(np.sqrt((k + g) / 2), 1 / np.maximum(np.sqrt(np.maximum((k - g) / 2, 0)), 1e-6)) - 1, d


def faces_of(bits):
    """triangles of a grid of faces, as vertex numbers of the grid"""
    r, c = bits.shape[0] + 1, bits.shape[1] + 1
    a = np.arange(r * c).reshape(r, c)[:-1, :-1]
    b, d, e = a + 1, a + c, a + c + 1
    p, q = (bits & 1) > 0, (bits & 2) > 0
    return np.concatenate([np.stack([a[p], d[p], b[p]], 1), np.stack([b[q], d[q], e[q]], 1)])


def meshes(file, step=2, flat=True, least=50, trusted=False):
    """all sheets of a label file, piece by piece. trusted: only where the space on one side at least has code 1. least: pieces with fewer triangles are left out"""
    h, q = sheets.heights(file)
    ax, low, n = int(q['axis']), q['low'].astype(float), q['number'].astype(int)
    um = SCAN[Path(file).stem.split('_z')[0]][0]
    g = np.unique(np.r_[np.arange(0, N, step), N - 1])
    up = 1 if len(n) < 2 or n[-1] > n[0] else -1                          # does the number rise along the axis
    c = np.concatenate([np.zeros((1, N, N), np.uint8), q['c'], np.zeros((1, N, N), np.uint8)])
    rest = [k for k in (0, 1, 2) if k != ax]
    turn = (np.cross(np.eye(3)[rest[0]], np.eye(3)[rest[1]]) @ np.eye(3)[ax]) * up      # rows and columns are laid so that the faces look to the higher number (counted in z y x, a mirror of x y z)
    out = []
    for i in range(len(n)):
        z = h[i]
        ok = np.isfinite(z)
        ok[ok] = (z[ok] >= 0) & (z[ok] <= N - 1)
        if trusted:
            ok &= (c[i] == 1) | (c[i + 1] == 1)
        if ok.sum() < 3:
            continue
        bad = np.pad(np.cumsum(np.cumsum(~ok, 0), 1), ((1, 0), (1, 0)))
        a, b = g[:-1], g[1:] + 1
        full = bad[np.ix_(b, b)] - bad[np.ix_(a, b)] - bad[np.ix_(b, a)] + bad[np.ix_(a, a)] == 0      # a cell with any gap in the label has no face, so holes stay holes
        piece, k = nd.label(full)
        for j, box in enumerate(nd.find_objects(piece), 1):
            cell = piece[box] == j
            if 2 * cell.sum() < least:
                continue
            R, S = g[box[0].start:box[0].stop + 1], g[box[1].start:box[1].stop + 1]
            v = np.zeros((len(R), len(S), 3))
            v[..., rest[0]], v[..., rest[1]], v[..., ax] = R[:, None], S[None], z[np.ix_(R, S)]
            code = np.stack([c[i][np.ix_(R, S)], c[i + 1][np.ix_(R, S)]][::up], -1)
            if turn > 0:                                                  # mirror the columns, then (a, c, b) turns the other way
                v, code, cell = v[:, ::-1], code[:, ::-1], cell[:, ::-1]
            use = np.zeros(cell.shape, bool)
            use = np.pad(cell, ((0, 1), (0, 1))) | np.pad(cell, ((1, 0), (0, 1))) | np.pad(cell, ((0, 1), (1, 0))) | np.pad(cell, ((1, 0), (1, 0)))
            bits = np.where(cell, 3, 0).astype(np.uint8)
            F = faces_of(bits)
            P = v.reshape(-1, 3)
            w = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
            m = np.stack([np.bincount(F.ravel(), np.repeat(w[:, e], 3), len(P)) for e in range(3)], 1)      # weighed by area
            to = np.full(len(P), -1)
            keep = np.flatnonzero(use.ravel())
            to[keep] = np.arange(len(keep))
            m = m[keep] / np.linalg.norm(m[keep], axis=1, keepdims=True)
            if m[:, ax].sum() * up < 0:
                m = -m
            xyz = (P[keep] + low)[:, ::-1]
            grid = np.where(use[..., None], v + low, np.nan)[..., ::-1]
            e = dict(number=int(n[i]), sheet=i, piece=j - 1, grid=grid.astype(np.float32), bits=bits, xyz=xyz.astype(np.float32), faces=to[F].astype(np.int32), normals=m[:, ::-1].astype(np.float32), code=code.reshape(-1, 2)[keep], area=float(np.linalg.norm(w, axis=1).sum() / 2 * (um * 1e-4) ** 2))
            if flat:
                U, s, d = unroll(xyz, to[F])
                U = U * (1, -1)                                           # y runs down in a picture
                t = np.linalg.lstsq(np.c_[U, np.ones(len(U))], xyz[:, 2], rcond=None)[0][:2]      # turned, never mirrored, so that y runs with z of the scan
                if np.hypot(*t) > 1e-3:
                    t = t / np.hypot(*t)
                    U = U @ np.array([[t[1], t[0]], [-t[0], t[1]]])
                e |= dict(flat=(U - U.min(0)).astype(np.float32), stretch=s.astype(np.float32), folded=int((d <= 0).sum()))
            out.append(e)
    return out


def look(z, X):
    """heights at places between the grid points"""
    i = np.clip(np.floor(X).astype(int), 0, N - 2)
    f = X - i
    a, b, f, g = i[..., 0], i[..., 1], f[..., 0], f[..., 1]
    return (z[a, b] * (1 - f) + z[a + 1, b] * f) * (1 - g) + (z[a, b + 1] * (1 - f) + z[a + 1, b + 1] * f) * g


def tight(z, gu, gv, a, b, nodes=25, turns=60):
    """lines from a to b (n, 2) pulled tight on the surface z: every node moves until the line has no sideways bend left. Lengths, and the lines as places about half a voxel apart"""
    X = a[:, None] + (b - a)[:, None] * np.linspace(0, 1, nodes)[None, :, None]
    k = nodes - 2
    solve = np.linalg.inv(2 * np.eye(k) - np.eye(k, k=1) - np.eye(k, k=-1))
    for _ in range(turns):
        P, q = np.concatenate([X, look(z, X)[..., None]], -1), X[:, 1:-1]
        d = P[:, 2:] - 2 * P[:, 1:-1] + P[:, :-2]
        g, h = look(gu, q), look(gv, q)
        r, s, e = d[..., 0] + g * d[..., 2], d[..., 1] + h * d[..., 2], 1 + g * g + h * h
        m = solve @ np.stack([((1 + h * h) * r - g * h * s) / e, ((1 + g * g) * s - g * h * r) / e], -1)
        X[:, 1:-1] = np.clip(q + m, 0, N - 1)
        if np.abs(m).max() < .02:
            break
    m = int(np.ceil(2 * np.linalg.norm(np.diff(X, axis=1), axis=2).sum(1).max())) + 2
    t = np.linspace(0, nodes - 1, m)
    i = np.minimum(t.astype(int), nodes - 2)
    Y = X[:, i] + (X[:, i + 1] - X[:, i]) * (t - i)[None, :, None]
    return np.linalg.norm(np.diff(np.concatenate([Y, look(z, Y)[..., None]], -1), axis=1), axis=2).sum(1), Y


def ways(h, a, b):
    """length of the shortest way over one sheet between points a and b (n, 2), rows and columns of the grid of heights h (side, side), nan where the sheet is missing. In voxels"""
    ok = np.isfinite(h)
    ok[ok] = (h[ok] >= 0) & (h[ok] < N)
    cell = ok[1:, 1:] & ok[1:, :-1] & ok[:-1, 1:] & ok[:-1, :-1]
    z = h[tuple(nd.distance_transform_edt(~ok, return_distances=False, return_indices=True))].astype(float)
    gu, gv = np.gradient(z)
    a, b = np.asarray(a, float), np.asarray(b, float)

    def free(Y):
        i = np.clip(np.floor(Y).astype(int), 0, N - 2)
        return cell[i[..., 0], i[..., 1]].all(-1)
    out, Y = tight(z, gu, gv, a, b)
    left = np.flatnonzero(~free(Y))
    if not len(left):
        return out
    e, R, C = [], *np.mgrid[:N, :N]                                       # the straight way leaves the sheet: go round, over steps to 32 neighbours that stay on it
    for i, j in ((0, 1), (1, 0), (1, 1), (1, -1), (1, 2), (2, 1), (1, -2), (2, -1), (1, 3), (3, 1), (1, -3), (3, -1), (2, 3), (3, 2), (2, -3), (3, -2)):
        r, c = slice(0, N - i), slice(max(0, -j), N - max(0, j))
        r2, c2 = slice(i, N), slice(max(0, -j) + j, N - max(0, j) + j)
        m = ok[r, c] & ok[r2, c2]
        if i * j or i + abs(j) > 1:
            for t in (np.arange(4 * max(i, abs(j))) + .5) / (4 * max(i, abs(j))):
                m &= cell[np.floor(R[r, c] + t * i).astype(int), np.floor(C[r, c] + t * j).astype(int)]
        w = np.sqrt(i * i + j * j + (z[r2, c2] - z[r, c]) ** 2)
        e.append(((R[r, c] * N + C[r, c])[m], (R[r2, c2] * N + C[r2, c2])[m], w[m]))
    e = [np.concatenate(v) for v in zip(*e)]
    G = coo_matrix((e[2], (e[0], e[1])), (N * N, N * N)).tocsr()
    A, B = ((np.rint(v[left]) @ (N, 1)).astype(int) for v in (a, b))
    for s in np.unique(A):
        D, back = dijkstra(G, directed=False, indices=s, return_predecessors=True)
        for k in left[A == s]:
            t = int(np.rint(b[k]) @ (N, 1))
            out[k] = D[t]
            if not np.isfinite(D[t]):
                continue
            L = [t]
            while L[-1] != s:
                L.append(back[L[-1]])
            Q, i, S = np.stack(np.divmod(np.array(L[::-1]), N), 1).astype(float), 0, 0.
            while i < len(Q) - 1:                                         # then the corners are cut wherever a tight line stays on the sheet
                j = np.unique(np.linspace(i + 1, len(Q) - 1, 24).astype(int))
                w, Y = tight(z, gu, gv, np.repeat(Q[i:i + 1], len(j), 0), Q[j], 13)
                f = np.flatnonzero(free(Y) & (w <= D[(Q[j] @ (N, 1)).astype(int)] - D[int(Q[i] @ (N, 1))] + 1e-6))
                if len(f):
                    i, S = j[f[-1]], S + w[f[-1]]
                else:
                    S += D[int(Q[i + 1] @ (N, 1))] - D[int(Q[i] @ (N, 1))]
                    i += 1
            out[k] = min(D[t], S)
    return out


def named(file, flat, least=1000):
    """the trusted pieces of a crop, each with an id made of part and centre, and where the label has one its place on the large flat piece that runs through many crops. The centre is then the point that carries this place"""
    q, part = np.load(file), file.parent.name
    h, L, at = sheets.heights(file)[0], meshes(file, trusted=True, flat=flat, least=least), {}
    for i, m in enumerate(L):
        u, v, k, r, c = q['anchor'][m['sheet']]
        if k >= 0:
            p = (np.insert(np.array([u, v], float), int(q['axis']), h[m['sheet'], u, v]) + q['low'])[::-1]
            d = np.linalg.norm(m['xyz'] - p, axis=1).min()
            if d < 2.5 and d < at.get(m['sheet'], (9.,))[0]:              # the point lies on this piece of the sheet
                at[m['sheet']] = d, i, p, int(k), (int(r), int(c))
    names = set()
    for i, m in enumerate(L):
        V = m['xyz']
        d, j, centre, k, place = at.get(m['sheet'], (9., -1, None, -1, None))
        if j != i:
            centre, k, place = V[((V - V.mean(0)) ** 2).sum(1).argmin()], -1, None
        x, y, z = np.rint(centre).astype(int)
        name = f'{part}-x{x:05d}-y{y:05d}-z{z:05d}'
        if name in names:                                                 # two sheets that touch in this very point
            name += f"-n{m['number']}"
        names.add(name)
        yield m | dict(large=k, id=name, group=str(uuid.uuid5(uuid.NAMESPACE_URL, f'KOLLEMA {part} {k}')) if k >= 0 else None, place=place, centre=centre)


def places(file):
    return [(m['id'], m['group'], m['place'], (file.parent.name, m['large']), SCAN[file.stem.split('_z')[0]][0], m['centre']) for m in named(file, False)]


def rows(file):
    """the trusted sheets of a crop as rows in the columns of ATLAS-30K"""
    um, url = SCAN[file.stem.split('_z')[0]]
    out, level = [], url.rstrip('/').split('/')[-1]
    for m in named(file, True):
        G, V, U = m['grid'], m['xyz'], m['flat']
        use, size = np.isfinite(G[..., 0]), np.ceil(U.max(0)).astype(int) + 1
        n, uv = np.zeros((*use.shape, 3), np.float32), np.full((*use.shape, 2), -1, np.float32)
        n[use], uv[use] = m['normals'], U / size
        x, y, z = np.moveaxis(np.where(use[..., None], G, -1).astype(np.float32), -1, 0)
        out.append(dict(id=m['id'], group_uuid=m['group'], scroll=file.parent.name, scan=url, scan_level=int(level) if level.isdigit() else 0, ct_source='volcomp' if 'volcomp' in url else 'original', voxel_um=um, size_vx=[2 * G.shape[1], 2 * G.shape[0]],
                        centre_xyz=np.rint(m['centre']).astype(int).tolist(), box_min_xyz=V.min(0).tolist(), box_max_xyz=V.max(0).tolist(), area_cm2=m['area'], flatten_size_px=size.tolist(), n_fibers=0, fibers=[],
                        x=x, y=y, z=z, nx=n[..., 0], ny=n[..., 1], nz=n[..., 2], u=uv[..., 0], v=uv[..., 1], triangles=m['bits'], number=m['number'], crop=file.stem))
    return out


def nested(L, kind):
    """a list of grids as one column, without a detour over python lists"""
    import pyarrow as pa
    r = np.cumsum([0] + [len(a) for a in L], dtype=np.int32)
    c = np.cumsum(np.r_[0, np.repeat([a.shape[1] for a in L], np.diff(r))], dtype=np.int32)
    return pa.ListArray.from_arrays(r, pa.ListArray.from_arrays(c, pa.array(np.concatenate([a.ravel() for a in L]).astype(kind))))


def write_atlas(files, out, procs, partners, shard=500):
    """surfaces/train-*.parquet and pairs/train-*.parquet with the names, types and meanings of ATLAS-30K, and two columns more: number of the sheet, crop"""
    import pyarrow as pa
    import pyarrow.parquet as pq

    import pairs
    f, i = pa.float32(), pa.int32()
    path = pa.list_(pa.struct([('score', f), ('points', pa.list_(pa.list_(f)))]))
    plain = dict(id=pa.string(), group_uuid=pa.string(), dist_emb_ready=pa.bool_(), n_partners=i, scroll=pa.string(), scan=pa.string(), scan_level=i, ct_source=pa.string(), voxel_um=f, size_vx=pa.list_(i), centre_xyz=pa.list_(i), box_min_xyz=pa.list_(f), box_max_xyz=pa.list_(f), area_cm2=f,
                 flatten_size_px=pa.list_(i), n_fibers=i, fibers=pa.list_(pa.struct([('id', i), ('score', f), ('spans', path), ('links', path)])))
    grids, more = dict.fromkeys(('x', 'y', 'z', 'nx', 'ny', 'nz', 'u', 'v'), np.float32) | dict(triangles=np.uint8), dict(number=i, crop=pa.string())
    for k in ('surfaces', 'pairs'):
        (out / k).mkdir(parents=True, exist_ok=True)
        assert not any((out / k).iterdir()), f'{out / k} is not empty'
    with Pool(procs) as p:
        groups, count, A, B, D, rng = {}, {}, [], [], [], np.random.default_rng(0)
        for L in p.imap(places, files, chunksize=4):
            for name, g, place, piece, um, centre in L:
                assert name not in count, ('two pieces with one name', name)
                count[name] = 0
                if g:
                    groups.setdefault(g, []).append((place, name, um, piece, centre))
        for L in groups.values():                                         # two patches of one large flat piece: the way between their centres on it
            if len(L) < 2:
                continue
            P, X, names = np.array([v[0] for v in L], float), np.array([v[4] for v in L]), np.array([v[1] for v in L])
            a, b = np.triu_indices(len(L), 1) if len(L) <= 2 * partners else np.sort(rng.integers(len(L), size=(2, partners * len(L) // 2)), 0)
            a, b = np.unique(np.stack([a, b])[:, a != b], axis=1)
            A, B, D = A + names[a].tolist(), B + names[b].tolist(), D + (np.maximum(pairs.measured(*L[0][3], P[a], P[b]), np.linalg.norm(X[a] - X[b], axis=1)) * L[0][2] / 1000).tolist()
        for name in A + B:
            count[name] += 1
        if D:                                                             # only the seven flat blocks and PHercParis4 have large sheets
            pq.write_table(pa.table(dict(surface_a=pa.array(A, pa.string()), surface_b=pa.array(B, pa.string()), distance_mm=pa.array(D, f))), out / 'pairs/train-00000-of-00001.parquet', compression='zstd')
        parts, w, n, m, area = [], None, 0, 0, 0.
        for R in p.imap(rows, files, chunksize=2):
            if not R:
                continue
            for r in R:
                r |= dict(n_partners=count[r['id']], dist_emb_ready=count[r['id']] > 0)
            t = pa.table({**{k: pa.array([r[k] for r in R], v) for k, v in plain.items()}, **{k: nested([r[k] for r in R], v) for k, v in grids.items()}, **{k: pa.array([r[k] for r in R], v) for k, v in more.items()}})
            if w is None:
                parts.append(out / 'surfaces' / f'part-{len(parts):05d}')
                w, m = pq.ParquetWriter(parts[-1], t.schema, compression='zstd'), 0
            w.write_table(t)
            n, m, area = n + len(R), m + len(R), area + sum(r['area_cm2'] for r in R)
            if m >= shard:
                w = w.close()
        if w:
            w.close()
    for k, q in enumerate(parts):
        q.rename(q.with_name(f'train-{k:05d}-of-{len(parts):05d}.parquet'))
    print(n, 'surfaces', round(area, 1), 'cm2,', len(D), 'pairs in', out)


def save(job):
    """one crop as one npz file (sheet k: vertices start[k] to start[k + 1], its triangles first[k] to first[k + 1] count from its own first vertex), or every sheet as a folder for VC3D"""
    file, out, tif = job
    L = meshes(file, flat=not tif)
    if not L:
        return 0, 0.
    folder = out / file.parent.name
    folder.mkdir(parents=True, exist_ok=True)
    if tif:
        import tifffile
        for m in L:
            name = f"{file.stem}_n{m['number']:+04d}_{m['piece']}"
            (folder / name).mkdir(exist_ok=True)
            for k, v in zip('xyz', np.moveaxis(np.nan_to_num(m['grid'], nan=-1), -1, 0)):
                tifffile.imwrite(folder / name / f'{k}.tif', v, compression='zlib')
            (folder / name / 'meta.json').write_text(json.dumps(dict(type='seg', uuid=name, format='tifxyz', scale=[.5, .5], area_cm2=round(m['area'], 6), bbox=[m['xyz'].min(0).tolist(), m['xyz'].max(0).tolist()])))
    else:
        np.savez_compressed(folder / f'{file.stem}.npz', start=np.cumsum([0] + [len(m['xyz']) for m in L]), first=np.cumsum([0] + [len(m['faces']) for m in L]), **{k: np.array([m[k] for m in L]) for k in ('number', 'piece', 'area')}, **{k: np.concatenate([m[k] for m in L]) for k in ('xyz', 'faces', 'normals', 'flat', 'code', 'stretch')})
    return len(L), sum(m['area'] for m in L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('labels', type=Path), ap.add_argument('out', type=Path), ap.add_argument('--part', nargs='*', default=[]), ap.add_argument('--atlas', action='store_true'), ap.add_argument('--tifxyz', action='store_true')
    ap.add_argument('--partners', type=int, default=40, help='with --atlas: about so many pairs a patch on a large piece'), ap.add_argument('--procs', type=int, default=8)
    a = ap.parse_args()
    F = sorted(p for d in a.labels.iterdir() if d.is_dir() and (not a.part or d.name in a.part) for p in d.glob('*_z*_y*_x*.npz'))
    assert F, f'no label files in {a.labels} for {a.part or "any part"}, one folder a part is expected'
    if a.atlas:
        return write_atlas(F, a.out, a.procs, a.partners)
    with Pool(a.procs) as p:
        R = list(p.imap(save, [(f, a.out, a.tifxyz) for f in F], chunksize=2))
    print(sum(r[0] for r in R), 'sheets of', len(F), 'crops', round(sum(r[1] for r in R), 1), 'cm2 in', a.out)


if __name__ == '__main__':
    main()
