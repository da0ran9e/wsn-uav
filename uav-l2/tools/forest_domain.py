"""Mission domain of a forest window bounded by the terrain (chatlog items 456-457), for forest_map.py --domain.

    python3 uav-l2/tools/forest_domain.py MAP_DIR [--cache DIR] [--area 25] [--stream 0.5] [--big 0.25] [--prefer lakes|none]
                                                  [--fig PNG]

MAP_DIR is paper/j1/maps-forest/<site>: mask.npz of osm_park.py --mask, and dem.npz, the elevation on a 25 m grid over the window,
written from the Terrarium tiles in --cache (osm_park.py's cache directory for the site) when it is missing. Steps, first worked out
in paper/j1/analysis/domain_units_1204.py (paper/j1/REVIEW-vi.md section 1.4):
  1 outlets: the window edge and the water, 25 m cells on a hole pixel by forest_map.py's rule (water, herbaceous wetland);
  2 priority-flood filling toward the outlets with a small gradient over flats (Barnes et al. 2014), steepest-descent flow on the
    filled surface, flow accumulation;
  3 streams drain at least --stream km²; a stream link runs from a head or a junction to the next junction; a land cell belongs to
    the link it drains to, and land draining straight into water or out of the window to the nearest unit over land. The units are
    sub-catchments bounded by ridges, shores and the window edge;
  4 water narrower than 100 m (no 4 x 4 square of cells fits in it: streams, channels, small ponds) does not split land, since a
    link reaches R_L = 106 m and forest_map.py's cells (R = 105 m) mostly stay land over it: it takes the unit of the nearest land
    cell, so the units of its two banks are adjacent. Candidates: from every unit inside the protected area and not cut by the
    window edge, adjacent units (over land or narrow water, inside the protected area, not cut by the edge) are added nearest
    first until the land reaches --area km²; the connected piece with the most land is kept, and candidates within 10 % of
    --area remain;
  5 lakes are the connected pieces of wide water; a lake is clear when it covers at least --big km² of the window. For each
    candidate: the shore it shares with clear lakes (25 m per cell edge), with any wide water, the share of the first in the
    second, and the detour of paths over it (median and p90, as forest_map.py: shortest path / the same without obstacles, pairs
    at least 1 km apart, on 175 m squares). --prefer lakes (default) takes, among the candidates whose shore is at least 80 % on
    clear lakes (a domain on a few distinct lakes rather than among scattered ponds, chatlog 457), the one with the largest
    detour p90 (lakes that paths must go round), then the longest clear-lake shore; with no such candidate the best product of
    clear-lake shore and share. --prefer none takes the candidate with the least shore, the lake-free control.
Writes MAP_DIR/domain.npz (the domain mask on the 25 m grid with the grid's half side and step, the seed unit, the scores) and
prints the best candidates; --fig: hillshade, clear lakes, other water, unit boundaries, the protected area, the domain (no text).
"""
import argparse, heapq, json, math, os
from collections import deque

import numpy as np
from scipy import ndimage
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

G = 25.0
NARROW = 4   # cells: water narrower than 100 m, about the reliable range R_L = 106 m of the forest channel, does not split land
BLOCK = 7    # cells: 175 m squares, about the area of a cell of R = 105 m, for the detour
NB8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def masks(map_dir):
    m = np.load(f"{map_dir}/mask.npz")
    shape, half, step = tuple(m["shape"]), float(m["half"]), float(m["step"])
    unpack = lambda k: np.unpackbits(m[k])[:shape[0] * shape[1]].reshape(shape).astype(bool)
    lc, aoi, ow, om = m["lc"], unpack("aoi"), unpack("osm_water"), unpack("osm_marsh")
    hole = np.isin(lc, (80, 90)) | ow | (om & ~np.isin(lc, (10, 95)))   # forest_map.py step 1
    g = np.arange(-half + G / 2, half, G)
    XX, YY = np.meshgrid(g, g)                                            # row 0 at the south edge, as mask.npz
    ix = np.clip(((XX + half) / step).astype(int), 0, shape[1] - 1)
    iy = np.clip(((YY + half) / step).astype(int), 0, shape[0] - 1)
    return hole[iy, ix], aoi[iy, ix], XX, YY, half, float(m["lat"]), float(m["lon"])


def dem(map_dir, cache, XX, YY, lat0, lon0):
    """Elevation on the 25 m grid: MAP_DIR/dem.npz, or bilinear from the cached Terrarium tiles (as osm_park.py step 4)."""
    path = f"{map_dir}/dem.npz"
    if os.path.exists(path):
        return np.load(path)["elev"].astype(float)
    from PIL import Image
    KX, KY = 111320 * math.cos(math.radians(lat0)), 111320.0
    lat, lon = lat0 + YY / KY, lon0 + XX / KX
    k = 2 ** 13
    tx, ty = (lon + 180) / 360 * k, (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * k
    TX, TY = range(int(tx.min()), int(tx.max()) + 1), range(int(ty.min()), int(ty.max()) + 1)
    mos = np.zeros((256 * len(TY), 256 * len(TX)))
    for j, t_y in enumerate(TY):
        for i, t_x in enumerate(TX):
            im = np.asarray(Image.open(f"{cache}/dem-13-{t_x}-{t_y}.png").convert("RGB"), dtype=float)
            mos[256 * j:256 * j + 256, 256 * i:256 * i + 256] = im[..., 0] * 256 + im[..., 1] + im[..., 2] / 256 - 32768
    c, r = (tx - TX[0]) * 256, (ty - TY[0]) * 256
    c0, r0 = np.clip(c.astype(int), 0, mos.shape[1] - 2), np.clip(r.astype(int), 0, mos.shape[0] - 2)
    fc, fr = c - c0, r - r0
    e = (mos[r0, c0] * (1 - fc) + mos[r0, c0 + 1] * fc) * (1 - fr) + (mos[r0 + 1, c0] * (1 - fc) + mos[r0 + 1, c0 + 1] * fc) * fr
    np.savez_compressed(path, elev=e.astype(np.float32), half=XX.max() + G / 2, step=G, lat=lat0, lon=lon0)
    return e


def units(elev, water, stream_km2):
    """Sub-catchment label of every land cell (steps 1-3)."""
    H, W = elev.shape
    outlet = water.copy()
    outlet[0, :] = outlet[-1, :] = outlet[:, 0] = outlet[:, -1] = True
    filled, done, heap = elev.copy(), outlet.copy(), []
    for i, j in zip(*np.nonzero(outlet)):
        heapq.heappush(heap, (elev[i, j], int(i), int(j)))
    while heap:
        z, i, j = heapq.heappop(heap)
        for di, dj in NB8:
            a, b = i + di, j + dj
            if 0 <= a < H and 0 <= b < W and not done[a, b]:
                done[a, b] = True
                filled[a, b] = max(elev[a, b], z + 1e-4)
                heapq.heappush(heap, (filled[a, b], a, b))
    down, best = np.full((H, W), -1), np.zeros((H, W))
    for di, dj in NB8:
        sh = np.full((H, W), np.inf)
        sh[max(-di, 0):H - max(di, 0), max(-dj, 0):W - max(dj, 0)] = filled[max(di, 0):H - max(-di, 0), max(dj, 0):W - max(-dj, 0)]
        s = (filled - sh) / math.hypot(di, dj)
        idx = (np.arange(H)[:, None] + di) * W + (np.arange(W)[None, :] + dj)
        up = s > best
        down[up], best[up] = idx[up], s[up]
    down[outlet] = -1
    order = np.argsort(-filled, axis=None)
    acc = np.ones(H * W)
    fd = down.ravel()
    for c in order:
        if fd[c] >= 0:
            acc[fd[c]] += acc[c]
    stream = (acc * G * G >= stream_km2 * 1e6) & ~outlet.ravel()
    link, ups, nxt = np.full(H * W, -1), {}, 0
    for c in order:
        if not stream[c]:
            continue
        u = ups.get(c, [])
        if len(u) == 1:
            link[c] = u[0]
        else:
            link[c], nxt = nxt, nxt + 1
        if fd[c] >= 0 and stream[fd[c]]:
            ups.setdefault(fd[c], []).append(link[c])
    unit = np.full(H * W, -1)
    for c in order[::-1]:
        if not outlet.ravel()[c]:
            unit[c] = link[c] if stream[c] else (unit[fd[c]] if fd[c] >= 0 else -1)
    unit = unit.reshape(H, W)
    land = ~water
    q = deque(map(tuple, np.argwhere(land & (unit >= 0))))
    while q:
        i, j = q.popleft()
        for di, dj in NB8:
            a, b = i + di, j + dj
            if 0 <= a < H and 0 <= b < W and land[a, b] and unit[a, b] < 0:
                unit[a, b] = unit[i, j]
                q.append((a, b))
    lab, _ = ndimage.label(land & (unit < 0), structure=np.ones((3, 3)))
    unit[lab > 0] = nxt + lab[lab > 0] - 1
    return unit, acc.reshape(H, W) * G * G / 1e6


def passable(water):
    """Narrow water (no NARROW x NARROW square fits in it: streams, channels, small ponds), which links cross, and wide water."""
    wide = ndimage.binary_opening(water, structure=np.ones((NARROW, NARROW)))
    return water & ~wide, wide


def detour(ext, sources=40, min_m=1000.0):
    """Median and p90 of the detour over the domain (land and the narrow water in it): on BLOCK x BLOCK squares at least half
    in it, shortest 8-neighbour path / the same path length without obstacles (octile), pairs at least min_m apart, `sources`
    sources; as forest_map.py's detour over the cells."""
    H, W = ext.shape
    h, w = H // BLOCK, W // BLOCK
    b = ext[:h * BLOCK, :w * BLOCK].reshape(h, BLOCK, w, BLOCK).mean(axis=(1, 3)) >= 0.5
    idx = -np.ones(b.shape, int)
    n = int(b.sum())
    idx[b] = np.arange(n)
    rows, cols, wts = [], [], []
    for di, dj, c in ((0, 1, 1.0), (1, 0, 1.0), (1, 1, math.sqrt(2)), (1, -1, math.sqrt(2))):
        a, bb = idx[0:h - di, max(0, -dj):w - max(0, dj)], idx[di:h, max(0, dj):w - max(0, -dj)]
        m = (a >= 0) & (bb >= 0)
        rows += a[m].tolist(); cols += bb[m].tolist(); wts += [c] * int(m.sum())
    src = np.random.default_rng(1).choice(n, min(sources, n), replace=False)
    dist = dijkstra(csr_matrix((wts, (rows, cols)), shape=(n, n)), directed=False, indices=src)
    iy, ix = np.nonzero(b)
    dx, dy = np.abs(ix[None, :] - ix[src][:, None]), np.abs(iy[None, :] - iy[src][:, None])
    free = np.maximum(dx, dy) + (math.sqrt(2) - 1) * np.minimum(dx, dy)
    far = np.hypot(dx, dy) * BLOCK * G >= min_m
    r = dist[far] / free[far]
    r = r[np.isfinite(r)]
    return float(np.median(r)), float(np.percentile(r, 90))


def candidates(unit, water, aoi, XX, YY, area_km2):
    """Step 4: one candidate domain per seed unit."""
    H, W = unit.shape
    cut = set(np.unique(np.concatenate([unit[0, :], unit[-1, :], unit[:, 0], unit[:, -1]])).tolist())
    narrow, _ = passable(water)
    _, (ii, jj) = ndimage.distance_transform_edt(water, return_indices=True)
    ext = unit[ii, jj]   # narrow water takes the unit of the nearest land cell, so the units of its two banks touch
    ok = (~water | narrow) & aoi & ~np.isin(ext, list(cut))
    okl = ok & ~water
    ids = [int(u) for u in np.unique(unit[okl])]
    flat = unit[okl]
    cx = dict(zip(ids, ndimage.mean(XX[okl], flat, ids)))
    cy = dict(zip(ids, ndimage.mean(YY[okl], flat, ids)))
    area = dict(zip(ids, ndimage.sum(np.ones(flat.size), flat, ids) * G * G / 1e6))
    nb = {u: set() for u in ids}
    for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1)):
        sa = (slice(0, H - di), slice(max(0, -dj), W - max(0, dj)))
        sb = (slice(di, H), slice(max(0, dj), W - max(0, -dj)))
        a, b = ext[sa], ext[sb]
        m = ok[sa] & ok[sb] & (a != b)
        for u, v in set(zip(a[m].tolist(), b[m].tolist())):
            if u in nb and v in nb:
                nb[u].add(v); nb[v].add(u)
    out = []
    for s0 in ids:
        d = lambda u: math.hypot(cx[u] - cx[s0], cy[u] - cy[s0])
        chosen, got, front = {s0}, area[s0], [(d(v), v) for v in nb[s0]]
        heapq.heapify(front)
        while got < area_km2 and front:
            _, v = heapq.heappop(front)
            if v not in chosen:
                chosen.add(v)
                got += area[v]
                for w in nb[v]:
                    if w not in chosen:
                        heapq.heappush(front, (d(w), w))
        dom = ok & np.isin(ext, list(chosen))
        lab, n = ndimage.label(dom, structure=np.ones((3, 3)))
        if n > 1:   # the piece with the most land
            dom = lab == 1 + np.argmax(np.bincount(lab[dom & ~water], minlength=n + 1)[1:])
        km2 = (dom & ~water).sum() * G * G / 1e6
        if abs(km2 - area_km2) <= 0.1 * area_km2:
            out.append(dict(seed=s0, units=len(chosen), land_km2=km2, mask=dom & ~water, ext=dom))
    return out


def shores(cands, wide, big_km2):
    """Step 5: clear-lake shore, all shore on wide water and their ratio, the detour, for every candidate."""
    lab, n = ndimage.label(wide, structure=np.ones((3, 3)))
    size = np.bincount(lab.ravel()) * G * G / 1e6
    clear = (size >= big_km2) & (np.arange(len(size)) > 0)
    H, W = wide.shape
    for c in cands:
        dom = c["mask"]
        all_m = big_m = 0.0
        ponds = set()
        for sa, sb in (((slice(None), slice(0, W - 1)), (slice(None), slice(1, W))),
                       ((slice(0, H - 1), slice(None)), (slice(1, H), slice(None)))):
            for x, y in ((dom[sa], lab[sb]), (dom[sb], lab[sa])):
                touch = y[x & (y > 0)]
                all_m += touch.size * G
                big_m += clear[touch].sum() * G
                ponds.update(int(t) for t in np.unique(touch) if not clear[t])
        c.update(shore_km=all_m / 1e3, clear_km=big_m / 1e3, clear_share=big_m / all_m if all_m else 0.0, ponds=len(ponds))
        c["detour_median"], c["detour_p90"] = detour(c["ext"])
    return lab, clear


def pick(cands, prefer):
    if prefer == "none":
        return min(cands, key=lambda c: (c["shore_km"], -c["land_km2"]))
    good = [c for c in cands if c["clear_share"] >= 0.8]
    if good:
        return max(good, key=lambda c: (c["detour_p90"], c["clear_km"]))
    return max(cands, key=lambda c: c["clear_km"] * c["clear_share"])


def convexity(mask, XX, YY):
    from scipy.spatial import ConvexHull
    return mask.sum() * G * G / ConvexHull(np.column_stack([XX[mask], YY[mask]])).volume


def figure(path, elev, water, wide, lab, clear, unit, aoi, dom, half):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    ext = (-half, half, -half, half)
    dzy, dzx = np.gradient(elev, G)
    sl, asp = np.arctan(np.hypot(dzx, dzy)), np.arctan2(-dzx, dzy)
    shade = np.clip(math.sin(math.radians(45)) * np.cos(sl) + math.cos(math.radians(45)) * np.sin(sl) * np.cos(math.radians(315) - asp), 0, 1)
    fig, ax = plt.subplots(figsize=(6.5, 6.5))
    ax.imshow(shade, origin="lower", extent=ext, cmap="Greys_r", vmin=0, vmax=1.2, alpha=0.55)
    ax.imshow(np.where(dom, 1.0, np.nan), origin="lower", extent=ext, cmap=ListedColormap(["#00b894"]), alpha=0.35, vmin=0, vmax=1)
    big = clear[lab] & wide
    ax.imshow(np.where(big, 1.0, np.nan), origin="lower", extent=ext, cmap=ListedColormap(["#257de0"]), vmin=0, vmax=1)
    ax.imshow(np.where(water & ~big, 1.0, np.nan), origin="lower", extent=ext, cmap=ListedColormap(["#9cc3ea"]), vmin=0, vmax=1)
    edge = np.zeros(unit.shape, bool)
    edge[:, :-1] |= unit[:, :-1] != unit[:, 1:]
    edge[:-1, :] |= unit[:-1, :] != unit[1:, :]
    ax.imshow(np.where(edge & ~water, 1.0, np.nan), origin="lower", extent=ext, cmap=ListedColormap(["#5a5a5a"]), vmin=0, vmax=1,
              interpolation="nearest", alpha=0.6)
    g = np.arange(-half + G / 2, half, G)
    ax.contour(g, g, aoi.astype(float), levels=[0.5], colors="#f47230", linewidths=1.6)
    ax.contour(g, g, dom.astype(float), levels=[0.5], colors="#00b894", linewidths=1.8)
    ax.set_xlim(-half, half); ax.set_ylim(-half, half); ax.set_aspect("equal"); ax.axis("off")
    fig.savefig(path, dpi=150, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("map_dir")
    ap.add_argument("--cache", default="")
    ap.add_argument("--area", type=float, default=25.0)
    ap.add_argument("--stream", type=float, default=0.5)
    ap.add_argument("--big", type=float, default=0.25)
    ap.add_argument("--prefer", choices=["lakes", "none"], default="lakes")
    ap.add_argument("--fig", default="")
    A = ap.parse_args()
    water, aoi, XX, YY, half, lat0, lon0 = masks(A.map_dir)
    elev = dem(A.map_dir, A.cache, XX, YY, lat0, lon0)
    unit, _ = units(elev, water, A.stream)
    cands = candidates(unit, water, aoi, XX, YY, A.area)
    assert cands, "no candidate domain near the area asked"
    _, wide = passable(water)
    lab, clear = shores(cands, wide, A.big)
    best = pick(cands, A.prefer)
    site = os.path.basename(os.path.normpath(A.map_dir))
    score = {k: (round(float(v), 3) if isinstance(v, float) else v) for k, v in best.items() if k not in ("mask", "ext")}
    score.update(convexity=round(convexity(best["mask"], XX, YY), 3), candidates=len(cands), prefer=A.prefer, big_km2=A.big,
                 area_km2=A.area, stream_km2=A.stream)
    np.savez_compressed(f"{A.map_dir}/domain.npz", domain=best["mask"], half=half, step=G, score=json.dumps(score))
    top = sorted(cands, key=lambda c: (c["clear_share"] >= 0.8, c["detour_p90"], c["clear_km"]), reverse=True)[:5]
    print(f"{site}: {len(cands)} candidates; chosen {json.dumps(score)}")
    for c in top:
        print(f"  seed {c['seed']}: {c['land_km2']:.1f} km2, clear-lake shore {c['clear_km']:.1f} km of {c['shore_km']:.1f} km "
              f"({100 * c['clear_share']:.0f} %), ponds {c['ponds']}, detour p90 {c['detour_p90']:.2f}")
    if A.fig:
        figure(A.fig, elev, water, wide, lab, clear, unit, aoi, best["mask"], half)


if __name__ == "__main__":
    main()
