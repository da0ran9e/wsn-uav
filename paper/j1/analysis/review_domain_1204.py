"""Checks of the forest maps on terrain-bounded domains (chatlog 457, paper/j1/REVIEW-vi.md section 1.5), as section 1.2 did for
the box maps, and the figure that compares them.

    SIGDROP_R=105 python3 paper/j1/analysis/review_domain_1204.py FOREST_DIR OUT_DIR [FIG_DIR]

FOREST_DIR holds dom-<site> (uav-l2/tools/forest_map.py --domain --seed 1 on paper/j1/maps-forest/kego-w20, algonquin-w20,
bausau) and p0b-<site> (the box maps phase 0 uses). Per site and map: land and lake cells, land / convex hull area of the cells,
detour p90 (as forest.json), devices on hole pixels, land cover under the devices, devices per cell, shore cells (land under
80 %), clusters (size, contiguity), distance from the BS and the land cover under it. Writes OUT_DIR/domain-maps.json, prints
it; figure rv4-domain-maps (without text and -labelled) in FIG_DIR (default paper/j1/figures): the three new maps drawn as
rv1-maps.
"""
import collections, csv, json, math, os, sys

os.environ.setdefault("SIGDROP_R", "105")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(f"{HERE}/../../..")
sys.path[:0] = [f"{ROOT}/uav-l2/tools"]
import numpy as np
from scipy.spatial import ConvexHull
from map_gen import AREA, NB, centre, corners
from forest_map import cells_of

FW, OUT = sys.argv[1], sys.argv[2]
FIG = sys.argv[3] if len(sys.argv) > 3 else f"{ROOT}/paper/j1/figures"
SITES = [("kego", "kego-w20", "Kẻ Gỗ"), ("algonquin", "algonquin-w20", "Algonquin"), ("bausau", "bausau", "Bàu Sấu")]
WC = {10: "cây", 20: "cây bụi", 30: "cỏ", 40: "cây trồng", 50: "xây dựng", 60: "đất trống", 95: "rừng ngập mặn", 100: "rêu"}


def mask(md):
    m = np.load(f"{ROOT}/paper/j1/maps-forest/{md}/mask.npz")
    shape, half, step = tuple(m["shape"]), float(m["half"]), float(m["step"])
    unpack = lambda k: np.unpackbits(m[k])[:shape[0] * shape[1]].reshape(shape).astype(bool)
    lc, aoi, ow, om = m["lc"], unpack("aoi"), unpack("osm_water"), unpack("osm_marsh")
    hole = np.isin(lc, (80, 90)) | ow | (om & ~np.isin(lc, (10, 95)))   # forest_map.py step 1
    return lc, aoi, hole, half, step


def load(W):
    own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
    dc = list(csv.DictReader(open(f"{W}/domain-cells.csv")))
    lakes = [(int(r["q"]), int(r["r"])) for r in dc if r["type"] == "lake"]
    dev = [(float(r["x"]), float(r["y"]), int(r["q"]), int(r["r"])) for k in sorted(set(own.values()))
           for r in csv.DictReader(open(f"{W}/c{k}-nodesin.csv"))]
    return own, lakes, dev, json.load(open(f"{W}/map.json")), json.load(open(f"{W}/forest.json"))


def connected(cells):
    s0 = next(iter(cells)); seen, st = {s0}, [s0]
    while st:
        h = st.pop()
        for d in NB:
            n2 = (h[0] + d[0], h[1] + d[1])
            if n2 in cells and n2 not in seen:
                seen.add(n2); st.append(n2)
    return len(seen) == len(cells)


def check(site, md):
    own, lakes, dev, mj, fj = load(f"{FW}/dom-{site}")
    domain = set(own)
    lc, aoi, hole, half, step = mask(md)
    xy = np.array([d[:2] for d in dev])
    ix = np.clip(((xy[:, 0] + half) / step).astype(int), 0, lc.shape[1] - 1)
    iy = np.clip(((xy[:, 1] + half) / step).astype(int), 0, lc.shape[0] - 1)
    # land share of every domain cell, as forest_map.py step 1
    g = np.arange(-half + step / 2, half, step)
    PX, PY = np.meshgrid(g, g)
    Q, Rr = cells_of(PX.ravel(), PY.ravel())
    keys = Q * 100000 + Rr
    uk, inv = np.unique(keys, return_inverse=True)
    n_aoi = np.bincount(inv, weights=aoi.ravel(), minlength=len(uk))
    n_hole = np.bincount(inv, weights=(hole & aoi).ravel(), minlength=len(uk))
    land_share = {(int(round(k / 100000)), int(k - round(k / 100000) * 100000)): 1 - nh / na
                  for k, na, nh in zip(uk, n_aoi, n_hole) if na > 0}
    per = collections.Counter((d[2], d[3]) for d in dev)
    cnt = np.array([per[h] for h in sorted(domain)])
    sizes = collections.Counter(own.values())
    dist = [math.dist(centre(h), mj["bs"]) / 1e3 for h in domain]
    cover = collections.Counter(int(v) for v in lc[iy, ix])
    bi, bj = int((mj["bs"][1] + half) / step), int((mj["bs"][0] + half) / step)
    in_win = 0 <= bi < lc.shape[0] and 0 <= bj < lc.shape[1]
    hull = lambda cells: len(cells) * AREA / ConvexHull(np.array([c for h in cells for c in corners(h)])).volume
    o_own, o_lakes, _, _, o_fj = load(f"{FW}/p0b-{site}")
    return dict(site=site, map_dir=md, land_cells=len(domain), lake_cells=len(lakes), land_km2=round(len(domain) * AREA / 1e6, 2),
                convexity=round(hull(domain), 3), detour_median=fj["detour_median"], detour_p90=fj["detour_p90"],
                devices=len(dev), on_hole=int(hole[iy, ix].sum()),
                cover={WC.get(k, str(k)): round(v / len(dev), 4) for k, v in sorted(cover.items())},
                per_cell=dict(min=int(cnt.min()), median=float(np.median(cnt)), max=int(cnt.max()), under10=int((cnt < 10).sum())),
                shore_cells=int(sum(land_share[h] < 0.8 for h in domain)), clusters=len(sizes),
                cluster_cells=sorted(sizes.values()),
                clusters_connected=all(connected({h for h, c in own.items() if c == k}) for k in sizes),
                bs=[round(v) for v in mj["bs"]], bs_km=dict(min=round(min(dist), 2), max=round(max(dist), 2)),
                bs_cover=(WC.get(int(lc[bi, bj]), str(int(lc[bi, bj]))) if not hole[bi, bj] else "nước") if in_win else "ngoài cửa sổ",
                bs_in_park=bool(aoi[bi, bj]) if in_win else None,
                box=dict(land_cells=len(o_own), lake_cells=len(o_lakes), convexity=round(hull(set(o_own)), 3),
                         detour_median=o_fj["detour_median"], detour_p90=o_fj["detour_p90"]))


def figure():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection, LineCollection
    from matplotlib.colors import ListedColormap, BoundaryNorm
    INK, INK2, SURF = "#191919", "#666666", "#ffffff"
    SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]   # as rv1-maps
    LAKE = "#e4e4e4"
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})
    bounds = [0, 10, 15, 20, 25, 30, 35, 45]
    for L in (False, True):
        fig, axs = plt.subplots(1, 3, figsize=(15, 5.6))
        for ax, (site, _, name) in zip(axs, SITES):
            own, lakes, dev, mj, _ = load(f"{FW}/dom-{site}")
            per = collections.Counter((d[2], d[3]) for d in dev)
            ax.add_collection(PolyCollection([corners(h) for h in lakes], facecolors=LAKE, edgecolors=SURF, linewidths=0.2))
            hs = sorted(own)
            pc = PolyCollection([corners(h) for h in hs], array=np.array([per[h] for h in hs]), cmap=ListedColormap(SEQ),
                                norm=BoundaryNorm(bounds, len(SEQ)), edgecolors=SURF, linewidths=0.15)
            ax.add_collection(pc)
            segs = []
            for h in hs:
                C = corners(h)
                for d in NB:
                    n2 = (h[0] + d[0], h[1] + d[1])
                    if n2 in own and own[n2] != own[h] and h < n2:
                        shared = [p for p in C if any(math.dist(p, q) < 1e-3 for q in corners(n2))]
                        if len(shared) == 2:
                            segs.append(shared)
            ax.add_collection(LineCollection(segs, colors=INK, linewidths=1.1))
            ax.plot(*mj["bs"], "^", color=INK, ms=8)
            ax.autoscale(); ax.set_aspect("equal"); ax.axis("off")
            if L:
                ax.set_title(name, loc="left", fontsize=11)
        if L:
            cb = fig.colorbar(pc, ax=axs, fraction=0.015, pad=0.01, ticks=bounds)
            cb.set_label("thiết bị mỗi cell", color=INK2)
            fig.suptitle("Ba bản đồ trên miền theo lưu vực con: cell tô theo số thiết bị, viền đen là ranh giới cụm, ô xám là hồ "
                         "trong bao lồi của miền, tam giác là trạm gốc", x=0.02, ha="left", fontsize=10, color=INK)
        fig.savefig(f"{FIG}/rv4-domain-maps{'-labelled' if L else ''}.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    res = [check(s, md) for s, md, _ in SITES]
    json.dump(res, open(f"{OUT}/domain-maps.json", "w"), indent=1, ensure_ascii=False)
    for r in res:
        print(json.dumps(r, ensure_ascii=False))
    figure()
    print("figures ok")
