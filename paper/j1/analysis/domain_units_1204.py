"""Terrain units of a forest window, for a mission domain bounded by real limits instead of a square box (chatlog 456).

    python3 paper/j1/analysis/domain_units_1204.py CACHE_ROOT OUT_DIR [FIG_DIR] [--area 25] [--stream 0.5]

CACHE_ROOT holds cache-<site>/ of paper/j1/analysis/osm_park.py (Terrarium tiles dem-13-*.png). For each of the three sites
(Kẻ Gỗ, Algonquin, Bàu Sấu), from paper/j1/maps-forest/<site>/mask.npz (window centre, 10 m land cover, protected area AOI):
  1 elevation on a 25 m grid over the 10 km window, bilinear from the cached tiles (as osm_park.py step 4);
  2 outlets: the window edge and the water, 25 m cells on a hole pixel by forest_map.py's rule (water, herbaceous wetland);
  3 priority-flood filling toward the outlets with a small gradient over flats (Barnes et al. 2014), steepest-descent (D8)
    flow on the filled surface, flow accumulation;
  4 streams are cells draining at least --stream km²; a stream link runs from a head or a junction to the next junction, and a
    land cell belongs to the link it drains to; land that drains straight into water or out of the window joins the
    neighbouring unit it touches most. The units are sub-catchments, bounded by ridges, shores and the window edge;
  5 a candidate domain: from the unit holding the centre of the map's current box, adjacent units (over land, inside the
    protected area, not cut by the window edge) are added nearest first until the land reaches --area km²; the largest
    connected piece is kept. Its boundary is ridges, lake shores and the protected-area boundary.
Writes OUT_DIR/units-<site>.npz (elevation, water, unit, candidate, on the 25 m grid) and OUT_DIR/units.json (units, their
areas, the candidate's land area and convexity next to the current map's), and FIG_DIR/rv3-units.png (no text) and
rv3-units-labelled.png: hillshade, water, streams, unit boundaries, protected-area boundary, current box, candidate domain.
"""
import argparse, collections, heapq, json, math, os, sys
from collections import deque

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import ConvexHull

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(f"{HERE}/../../..")
SITES = [("kego", "Kẻ Gỗ", (1000, -1500, 6.0)), ("algonquin", "Algonquin", (-500, -1500, 6.0)),
         ("bausau", "Bàu Sấu", (-1850, 650, 5.3))]   # box centre (m) and size (km) of the maps in use (forest.json)
G = 25.0
NB8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def load(site, cache):
    m = np.load(f"{ROOT}/paper/j1/maps-forest/{site}/mask.npz")
    shape, half, step = tuple(m["shape"]), float(m["half"]), float(m["step"])
    lat0, lon0 = float(m["lat"]), float(m["lon"])
    unpack = lambda k: np.unpackbits(m[k])[:shape[0] * shape[1]].reshape(shape).astype(bool)
    lc, aoi, ow, om = m["lc"], unpack("aoi"), unpack("osm_water"), unpack("osm_marsh")
    hole = np.isin(lc, (80, 90)) | ow | (om & ~np.isin(lc, (10, 95)))   # forest_map.py step 1
    g = np.arange(-half + G / 2, half, G)
    XX, YY = np.meshgrid(g, g)                                            # row 0 at the south edge, as mask.npz
    KX, KY = 111320 * math.cos(math.radians(lat0)), 111320.0
    lat, lon = lat0 + YY / KY, lon0 + XX / KX
    k = 2 ** 13
    tx = (lon + 180) / 360 * k
    ty = (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * k
    TX, TY = range(int(tx.min()), int(tx.max()) + 1), range(int(ty.min()), int(ty.max()) + 1)
    mos = np.zeros((256 * len(TY), 256 * len(TX)))
    for j, t_y in enumerate(TY):
        for i, t_x in enumerate(TX):
            im = np.asarray(Image.open(f"{cache}/dem-13-{t_x}-{t_y}.png").convert("RGB"), dtype=float)
            mos[256 * j:256 * j + 256, 256 * i:256 * i + 256] = im[..., 0] * 256 + im[..., 1] + im[..., 2] / 256 - 32768
    c, r = (tx - TX[0]) * 256, (ty - TY[0]) * 256
    c0, r0 = np.clip(c.astype(int), 0, mos.shape[1] - 2), np.clip(r.astype(int), 0, mos.shape[0] - 2)
    fc, fr = c - c0, r - r0
    dem = (mos[r0, c0] * (1 - fc) + mos[r0, c0 + 1] * fc) * (1 - fr) + (mos[r0 + 1, c0] * (1 - fc) + mos[r0 + 1, c0 + 1] * fc) * fr
    ix = np.clip(((XX + half) / step).astype(int), 0, shape[1] - 1)
    iy = np.clip(((YY + half) / step).astype(int), 0, shape[0] - 1)
    return dem, hole[iy, ix], aoi[iy, ix], XX, YY, half


def units(dem, water, stream_km2):
    H, W = dem.shape
    outlet = water.copy()
    outlet[0, :] = outlet[-1, :] = outlet[:, 0] = outlet[:, -1] = True
    filled, done, heap = dem.copy(), outlet.copy(), []
    for i, j in zip(*np.nonzero(outlet)):
        heapq.heappush(heap, (dem[i, j], int(i), int(j)))
    while heap:   # priority flood
        z, i, j = heapq.heappop(heap)
        for di, dj in NB8:
            a, b = i + di, j + dj
            if 0 <= a < H and 0 <= b < W and not done[a, b]:
                done[a, b] = True
                filled[a, b] = max(dem[a, b], z + 1e-4)
                heapq.heappush(heap, (filled[a, b], a, b))
    down = np.full((H, W), -1)
    best = np.zeros((H, W))
    for di, dj in NB8:   # steepest descent on the filled surface
        sh = np.full((H, W), np.inf)
        sh[max(-di, 0):H - max(di, 0), max(-dj, 0):W - max(dj, 0)] = filled[max(di, 0):H - max(-di, 0), max(dj, 0):W - max(-dj, 0)]
        s = (filled - sh) / math.hypot(di, dj)
        idx = (np.arange(H)[:, None] + di) * W + (np.arange(W)[None, :] + dj)
        up = s > best
        down[up], best[up] = idx[up], s[up]
    down[outlet] = -1
    order = np.argsort(-filled, axis=None)   # upstream first
    acc = np.ones(H * W)
    flat_down = down.ravel()
    for c in order:
        d = flat_down[c]
        if d >= 0:
            acc[d] += acc[c]
    stream = (acc * G * G >= stream_km2 * 1e6) & ~outlet.ravel()
    link, ups = np.full(H * W, -1), collections.defaultdict(list)
    nxt = 0
    for c in order:   # stream links, upstream first
        if not stream[c]:
            continue
        u = ups[c]
        if len(u) == 1:
            link[c] = u[0]
        else:
            link[c], nxt = nxt, nxt + 1
        d = flat_down[c]
        if d >= 0 and stream[d]:
            ups[d].append(link[c])
    unit = np.full(H * W, -1)
    for c in order[::-1]:   # downstream first
        if outlet.ravel()[c]:
            continue
        unit[c] = link[c] if stream[c] else (unit[flat_down[c]] if flat_down[c] >= 0 else -1)
    unit = unit.reshape(H, W)
    land = ~water   # the edge cells are outlets for the flow but still land
    q = deque(map(tuple, np.argwhere(land & (unit >= 0))))
    while q:   # land draining straight to water or out of the window: the unit of the nearest unit cell over land
        i, j = q.popleft()
        for di, dj in NB8:
            a, b = i + di, j + dj
            if 0 <= a < H and 0 <= b < W and land[a, b] and unit[a, b] < 0:
                unit[a, b] = unit[i, j]
                q.append((a, b))
    lab, n = ndimage.label(land & (unit < 0), structure=np.ones((3, 3)))
    unit[lab > 0] = nxt + lab[lab > 0] - 1   # land with no unit around it (islands without a stream): one unit each
    return unit, acc.reshape(H, W) * G * G / 1e6, land


def candidate(unit, land, aoi, XX, YY, seed_xy, area_km2):
    """Units grown from the seed over land inside the protected area; units cut by the window edge are left out (their
    boundary there is the window, not the terrain). The domain is the largest connected piece of the chosen land."""
    H, W = unit.shape
    cut = set(np.unique(np.concatenate([unit[0, :], unit[-1, :], unit[:, 0], unit[:, -1]])).tolist())
    ok = land & aoi & ~np.isin(unit, list(cut))
    ids = np.unique(unit[ok])
    cen = {u: (XX[ok & (unit == u)].mean(), YY[ok & (unit == u)].mean()) for u in ids}
    area = {u: (ok & (unit == u)).sum() * G * G / 1e6 for u in ids}
    nb = collections.defaultdict(set)
    for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1)):   # adjacency over land inside the protected area: cell (i, j) and (i+di, j+dj)
        sa = (slice(0, H - di), slice(max(0, -dj), W - max(0, dj)))
        sb = (slice(di, H), slice(max(0, dj), W - max(0, -dj)))
        a, b = unit[sa], unit[sb]
        m = ok[sa] & ok[sb] & (a != b)
        for u, v in set(zip(a[m].tolist(), b[m].tolist())):
            nb[u].add(v); nb[v].add(u)
    d = np.hypot(XX - seed_xy[0], YY - seed_xy[1])
    d[~ok] = np.inf
    s0 = unit.flat[np.argmin(d)]
    dist = lambda u: math.dist(cen[u], seed_xy)
    chosen, got, front = {s0}, area[s0], [(dist(v), v) for v in nb[s0]]
    heapq.heapify(front)
    while got < area_km2 and front:
        _, v = heapq.heappop(front)
        if v in chosen:
            continue
        chosen.add(v)
        got += area[v]
        for w in nb[v]:
            if w not in chosen:
                heapq.heappush(front, (dist(w), w))
    dom = ok & np.isin(unit, list(chosen))
    lab, n = ndimage.label(dom, structure=np.ones((3, 3)))
    if n > 1:
        dom = lab == 1 + np.argmax(np.bincount(lab.ravel())[1:])
    return dom, dom.sum() * G * G / 1e6, len(chosen)


def convexity(mask, XX, YY):
    pts = np.column_stack([XX[mask], YY[mask]])
    return mask.sum() * G * G / ConvexHull(pts).volume


def figure(res, fig_dir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    INK, INK2, SURF = "#191919", "#666666", "#ffffff"
    WATER, STREAM, UNIT, PARK, DOM = "#9cc3ea", "#3f7fcf", "#5a5a5a", "#f47230", "#00b894"
    for L in (False, True):
        fig, axs = plt.subplots(1, 3, figsize=(16, 5.9))
        for ax, (site, name, (bx, by, bk)), r in zip(axs, SITES, res):
            dem, water, unit, dom, aoi, acc, half = r["dem"], r["water"], r["unit"], r["dom"], r["aoi"], r["acc"], r["half"]
            ext = (-half, half, -half, half)
            dzy, dzx = np.gradient(dem, G)
            slope = np.arctan(np.hypot(dzx, dzy))
            asp = np.arctan2(-dzx, dzy)
            shade = np.clip(np.sin(math.radians(45)) * np.cos(slope) + np.cos(math.radians(45)) * np.sin(slope) * np.cos(math.radians(315) - asp), 0, 1)
            ax.imshow(shade, origin="lower", extent=ext, cmap="Greys_r", vmin=0, vmax=1.2, alpha=0.55)
            ax.imshow(np.where(dom, 1.0, np.nan), origin="lower", extent=ext, cmap=ListedColormap([DOM]), alpha=0.35, vmin=0, vmax=1)
            ax.imshow(np.where(water, 1.0, np.nan), origin="lower", extent=ext, cmap=ListedColormap([WATER]), vmin=0, vmax=1)
            ax.imshow(np.where((acc >= 0.5) & ~water, 1.0, np.nan), origin="lower", extent=ext, cmap=ListedColormap([STREAM]),
                      vmin=0, vmax=1, interpolation="nearest")
            g = np.arange(-half + G / 2, half, G)
            edge = np.zeros(unit.shape, bool)   # unit boundaries on land: a cell whose east or north neighbour is another unit
            edge[:, :-1] |= unit[:, :-1] != unit[:, 1:]
            edge[:-1, :] |= unit[:-1, :] != unit[1:, :]
            edge &= ~water
            ax.imshow(np.where(edge, 1.0, np.nan), origin="lower", extent=ext, cmap=ListedColormap([UNIT]), vmin=0, vmax=1,
                      interpolation="nearest", alpha=0.75)
            ax.contour(g, g, aoi.astype(float), levels=[0.5], colors=PARK, linewidths=1.6)
            ax.contour(g, g, dom.astype(float), levels=[0.5], colors=DOM, linewidths=1.6)
            b = bk * 500
            ax.plot([bx - b, bx + b, bx + b, bx - b, bx - b], [by - b, by - b, by + b, by + b, by - b], color=INK, lw=1.4, ls="--")
            ax.set_xlim(-half, half); ax.set_ylim(-half, half); ax.set_aspect("equal"); ax.axis("off")
            if L:
                ax.set_title(f"{name}: {r['n_units']} lưu vực con; miền thử {r['dom_km2']:.1f} km² đất".replace(".", ","),
                             loc="left", fontsize=10)
        if L:
            from matplotlib.lines import Line2D
            from matplotlib.patches import Patch
            h = [Patch(color=WATER, label="nước, đầm lầy cỏ"), Line2D([], [], color=STREAM, lw=1.5, label="dòng chảy tính từ địa hình"),
                 Line2D([], [], color=UNIT, lw=0.8, label="ranh giới lưu vực con (sống núi)"),
                 Line2D([], [], color=PARK, lw=1.6, label="ranh giới khu bảo tồn"),
                 Line2D([], [], color=INK, lw=1.4, ls="--", label="hộp vuông đang dùng"),
                 Patch(facecolor=DOM, alpha=0.5, edgecolor=DOM, label="miền thử ghép từ lưu vực con")]
            fig.legend(handles=h, loc="lower center", ncol=6, fontsize=8.5, frameon=False, bbox_to_anchor=(0.5, -0.02))
        fig.savefig(f"{fig_dir}/rv3-units{'-labelled' if L else ''}.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cache_root"); ap.add_argument("out"); ap.add_argument("figs", nargs="?", default=f"{ROOT}/paper/j1/figures")
    ap.add_argument("--area", type=float, default=25.0)
    ap.add_argument("--stream", type=float, default=0.5)
    A = ap.parse_args()
    os.makedirs(A.out, exist_ok=True)
    res, summary = [], []
    for site, name, (bx, by, bk) in SITES:
        dem, water, aoi, XX, YY, half = load(site, f"{A.cache_root}/cache-{site}")
        unit, acc, land = units(dem, water, A.stream)
        dom, km2, n = candidate(unit, land, aoi, XX, YY, (bx, by), A.area)
        b = bk * 500
        box = land & aoi & (np.abs(XX - bx) <= b) & (np.abs(YY - by) <= b)
        sizes = np.array([(land & aoi & (unit == u)).sum() * G * G / 1e6 for u in np.unique(unit[land & aoi])])
        np.savez_compressed(f"{A.out}/units-{site}.npz", dem=dem.astype(np.float32), water=water, unit=unit.astype(np.int32),
                            candidate=dom, aoi=aoi)
        s = dict(site=site, elev_min=round(float(dem[land].min())), elev_max=round(float(dem[land].max())),
                 units=int(len(sizes)), unit_km2_median=round(float(np.median(sizes)), 2), unit_km2_p90=round(float(np.percentile(sizes, 90)), 2),
                 candidate_units=n, candidate_land_km2=round(float(km2), 2), candidate_convexity=round(convexity(dom, XX, YY), 3),
                 box_land_km2=round(float(box.sum() * G * G / 1e6), 2), box_convexity=round(convexity(box, XX, YY), 3))
        summary.append(s)
        print(json.dumps(s, ensure_ascii=False))
        res.append(dict(dem=dem, water=water, unit=unit, dom=dom, aoi=aoi, acc=acc, half=half, n_units=len(sizes), dom_km2=km2))
    json.dump(summary, open(f"{A.out}/units.json", "w"), indent=1, ensure_ascii=False)
    figure(res, A.figs)
    print("figure ok")
