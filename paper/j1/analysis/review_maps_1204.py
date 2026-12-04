"""Review of the forest maps (chatlog 455, paper/j1/REVIEW-vi.md section 1): checks and figures.

    SIGDROP_R=105 python3 paper/j1/analysis/review_maps_1204.py FOREST_DIR OUT_DIR [FIG_DIR]

FOREST_DIR holds p0b-<site> (the maps phase 0 uses, uav-l2/tools/forest_map.py through mission.py --forest, --box 6 / 6 / 5.3,
--seed 1) and p0dep. Per site: devices on hole pixels (water, herbaceous wetland) of paper/j1/maps-forest/<site>/mask.npz, land
cover under the devices, devices per cell, land share of each cell, clusters (size, contiguity), distance from the BS; and the box
scan of forest_map.py step 2 redone with the detour p90 of every box position (pairs at least 1 km apart, 40 sources, as
forest.json), for the whole 10 km window and every box of the size used. Writes OUT_DIR/maps.json and OUT_DIR/boxes-<site>.json
and prints a summary; figures rv1-maps and rv2-boxes (each without text and -labelled) in FIG_DIR (default paper/j1/figures).
"""
import collections, csv, json, math, os, random, sys
from collections import deque

os.environ.setdefault("SIGDROP_R", "105")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(f"{HERE}/../../..")
sys.path[:0] = [f"{ROOT}/uav-l2/tools"]
import numpy as np
from map_gen import AREA, NB, R, centre, corners
from forest_map import cells_of, components

FW, OUT = sys.argv[1], sys.argv[2]
FIG = sys.argv[3] if len(sys.argv) > 3 else f"{ROOT}/paper/j1/figures"
SITES = [("kego", "Kẻ Gỗ", 6.0), ("algonquin", "Algonquin", 6.0), ("bausau", "Bàu Sấu", 5.3)]
WC = {10: "cây", 20: "cây bụi", 30: "cỏ", 40: "cây trồng", 50: "xây dựng", 60: "đất trống", 95: "rừng ngập mặn", 100: "rêu"}
hexd = lambda u, v: (abs(u[0] - v[0]) + abs(u[1] - v[1]) + abs(u[0] + u[1] - v[0] - v[1])) // 2


def mask(site):
    m = np.load(f"{ROOT}/paper/j1/maps-forest/{site}/mask.npz")
    shape, half, step = tuple(m["shape"]), float(m["half"]), float(m["step"])
    unpack = lambda k: np.unpackbits(m[k])[:shape[0] * shape[1]].reshape(shape).astype(bool)
    lc, aoi, ow, om = m["lc"], unpack("aoi"), unpack("osm_water"), unpack("osm_marsh")
    hole = np.isin(lc, (80, 90)) | ow | (om & ~np.isin(lc, (10, 95)))   # forest_map.py step 1
    return lc, aoi, hole, half, step


def lattice(lc, aoi, hole, half, step):
    """Land and lake cells of the whole window, as forest_map.py step 1."""
    g = np.arange(-half + step / 2, half, step)
    PX, PY = np.meshgrid(g, g)
    Q, Rr = cells_of(PX.ravel(), PY.ravel())
    keys = Q * 100000 + Rr
    uk, inv, npx = np.unique(keys, return_inverse=True, return_counts=True)
    n_aoi = np.bincount(inv, weights=aoi.ravel(), minlength=len(uk))
    n_hole = np.bincount(inv, weights=(hole & aoi).ravel(), minlength=len(uk))
    hexes = [(int(round(k / 100000)), int(k - round(k / 100000) * 100000)) for k in uk]
    ok = (npx >= 0.5 * AREA / step ** 2) & (n_aoi >= 0.5 * npx)
    land = {h: 1 - nh / na for h, o, na, nh in zip(hexes, ok, n_aoi, n_hole) if o and nh < 0.5 * na}
    lake = {h for h, o, na, nh in zip(hexes, ok, n_aoi, n_hole) if o and nh >= 0.5 * na}
    return land, lake


def detour(domain):
    ratio, dl = [], sorted(domain)
    for s0 in random.Random(1).sample(dl, min(40, len(dl))):
        dist, dq = {s0: 0}, deque([s0])
        while dq:
            h = dq.popleft()
            for d in NB:
                n2 = (h[0] + d[0], h[1] + d[1])
                if n2 in domain and n2 not in dist:
                    dist[n2] = dist[h] + 1
                    dq.append(n2)
        ratio += [dist[v] / hexd(s0, v) for v in dl if v in dist and math.dist(centre(s0), centre(v)) >= 1000]
    return float(np.percentile(ratio, 90))


def boxes(land, lake, half, boxkm):
    b, rows = boxkm * 1000, []
    inb = lambda h, cx, cy: abs(centre(h)[0] - cx) <= b / 2 and abs(centre(h)[1] - cy) <= b / 2
    for cx in np.arange(-half + b / 2, half - b / 2 + 1, 500.0):
        for cy in np.arange(-half + b / 2, half - b / 2 + 1, 500.0):
            L = [h for h in land if inb(h, cx, cy)]
            K = {h for h in lake if inb(h, cx, cy)}
            if not L:
                continue
            D = set(components(L)[0])
            edges = sum(1 for h in D for d in NB if (h[0] + d[0], h[1] + d[1]) in K)
            rows.append(dict(cx=float(cx), cy=float(cy), land=len(D), lake=len(K), share=len(K) / (len(D) + len(K)),
                             edges=edges, p90=detour(D)))
    chosen = max(rows, key=lambda r: (0.10 <= r["share"] <= 0.35, r["edges"]))   # forest_map.py step 2
    for r in rows:
        r["chosen"] = r is chosen
    return rows


def check(site, boxkm):
    W = f"{FW}/p0b-{site}"
    mj = json.load(open(f"{W}/map.json"))
    own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
    dc = list(csv.DictReader(open(f"{W}/domain-cells.csv")))
    domain = {(int(r["q"]), int(r["r"])) for r in dc if r["type"] == "land"}
    dev = [(float(r["x"]), float(r["y"]), int(r["q"]), int(r["r"])) for k in sorted(set(own.values()))
           for r in csv.DictReader(open(f"{W}/c{k}-nodesin.csv"))]
    lc, aoi, hole, half, step = mask(site)
    land, lake = lattice(lc, aoi, hole, half, step)
    xy = np.array([d[:2] for d in dev])
    ix = np.clip(((xy[:, 0] + half) / step).astype(int), 0, lc.shape[1] - 1)
    iy = np.clip(((xy[:, 1] + half) / step).astype(int), 0, lc.shape[0] - 1)
    per = collections.Counter((d[2], d[3]) for d in dev)
    cnt = np.array([per[h] for h in sorted(domain)])
    share = np.array([land[h] for h in sorted(domain)])
    sizes = collections.Counter(own.values())

    def connected(cells):
        s0 = next(iter(cells)); seen, st = {s0}, [s0]
        while st:
            h = st.pop()
            for d in NB:
                n2 = (h[0] + d[0], h[1] + d[1])
                if n2 in cells and n2 not in seen:
                    seen.add(n2); st.append(n2)
        return len(seen) == len(cells)
    dist = [math.dist(centre(h), mj["bs"]) / 1e3 for h in domain]
    cover = collections.Counter(int(v) for v in lc[iy, ix])
    whole = set(components(list(land))[0])
    rows = boxes(land, lake, half, boxkm)
    json.dump(rows, open(f"{OUT}/boxes-{site}.json", "w"))
    return dict(site=site, land_cells=len(domain), devices=len(dev), on_hole=int(hole[iy, ix].sum()),
                cover={WC.get(k, str(k)): round(v / len(dev), 4) for k, v in sorted(cover.items())},
                per_cell=dict(min=int(cnt.min()), p5=float(np.percentile(cnt, 5)), median=float(np.median(cnt)),
                              max=int(cnt.max()), under10=int((cnt < 10).sum())),
                shore_cells=int((share < 0.8).sum()), clusters=len(sizes), cluster_cells=sorted(sizes.values()),
                clusters_connected=all(connected({h for h, c in own.items() if c == k}) for k in sizes),
                bs_km=dict(min=round(min(dist), 2), max=round(max(dist), 2)),
                detour_p90_box=round(detour(domain), 3), detour_p90_window=round(detour(whole), 3),
                box_detour_p90=dict(chosen=round(next(r["p90"] for r in rows if r["chosen"]), 3),
                                    max_same_rule=max((round(r["p90"], 3) for r in rows if 0.10 <= r["share"] <= 0.35
                                                       and r["land"] >= 850), default=None),
                                    max_any=round(max(r["p90"] for r in rows), 3)))


def figures():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection, LineCollection
    from matplotlib.colors import ListedColormap, BoundaryNorm
    INK, INK2, GRID, SURF = "#191919", "#666666", "#e6e6e6", "#ffffff"
    CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
    SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
    LAKE = "#e4e4e4"   # lakes grey, as fig_p0energy_1202.py, so that they do not read as the lowest device bin
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK2, "xtick.color": INK2,
                         "ytick.color": INK2, "text.color": INK, "axes.spines.top": False, "axes.spines.right": False,
                         "figure.facecolor": SURF, "axes.facecolor": SURF, "legend.frameon": False})

    def save(fig, name, L):
        fig.savefig(f"{FIG}/{name}{'-labelled' if L else ''}.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)

    # rv1: the three maps, cells coloured by devices, cluster borders, lakes, BS
    bounds = [0, 10, 15, 20, 25, 30, 35, 45]
    for L in (False, True):
        fig, axs = plt.subplots(1, 3, figsize=(15, 5.6))
        for ax, (site, name, _) in zip(axs, SITES):
            W = f"{FW}/p0b-{site}"
            own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
            dc = list(csv.DictReader(open(f"{W}/domain-cells.csv")))
            lakes = [(int(r["q"]), int(r["r"])) for r in dc if r["type"] == "lake"]
            per = collections.Counter((int(r["q"]), int(r["r"])) for k in sorted(set(own.values()))
                                      for r in csv.DictReader(open(f"{W}/c{k}-nodesin.csv")))
            ax.add_collection(PolyCollection([corners(h) for h in lakes], facecolors=LAKE, edgecolors=SURF, linewidths=0.2))
            hs = sorted(own)
            pc = PolyCollection([corners(h) for h in hs], array=np.array([per[h] for h in hs]), cmap=ListedColormap(SEQ),
                                norm=BoundaryNorm(bounds, len(SEQ)), edgecolors=SURF, linewidths=0.15)
            ax.add_collection(pc)
            segs = []   # cluster borders: the cell edges between two clusters
            for h in hs:
                C = corners(h)
                for i, d in enumerate(NB):
                    n2 = (h[0] + d[0], h[1] + d[1])
                    if n2 in own and own[n2] != own[h] and h < n2:
                        c2 = corners(n2)
                        shared = [p for p in C if any(math.dist(p, q) < 1e-3 for q in c2)]
                        if len(shared) == 2:
                            segs.append(shared)
            ax.add_collection(LineCollection(segs, colors=INK, linewidths=1.1))
            bs = json.load(open(f"{W}/map.json"))["bs"]
            ax.plot(*bs, "^", color=INK, ms=8)
            ax.autoscale(); ax.set_aspect("equal"); ax.axis("off")
            if L:
                ax.set_title(name, loc="left", fontsize=11)
        if L:
            cb = fig.colorbar(pc, ax=axs, fraction=0.015, pad=0.01, ticks=bounds)
            cb.set_label("thiết bị mỗi cell", color=INK2)
            fig.suptitle("Ba bản đồ: cell tô theo số thiết bị, viền đen là ranh giới cụm, ô xám là hồ, tam giác là trạm gốc",
                         x=0.02, ha="left", fontsize=10, color=INK)
        save(fig, "rv1-maps", L)

    # rv2: Algonquin's window with the chosen box, and every box position: lake share against detour p90
    site = "algonquin"
    lc, aoi, hole, half, step = mask(site)
    land, lake = lattice(lc, aoi, hole, half, step)
    data = {s: json.load(open(f"{OUT}/boxes-{s}.json")) for s, _, _ in SITES}
    for L in (False, True):
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 5.6), gridspec_kw={"width_ratios": [1, 1.15]})
        a1.add_collection(PolyCollection([corners(h) for h in lake], facecolors=LAKE, edgecolors=SURF, linewidths=0.15))
        a1.add_collection(PolyCollection([corners(h) for h in land], facecolors="#9fc79a", edgecolors=SURF, linewidths=0.15))
        rows = data[site]
        ch = next(r for r in rows if r["chosen"])
        top = max(rows, key=lambda r: r["p90"])
        for r, col, lab in ((ch, INK, "hộp đã chọn"), (top, CAT[7], f"hộp vòng nhất (hồ chiếm {100 * top['share']:.0f} %)")):
            b = 6000
            a1.plot([r["cx"] - b / 2, r["cx"] + b / 2, r["cx"] + b / 2, r["cx"] - b / 2, r["cx"] - b / 2],
                    [r["cy"] - b / 2, r["cy"] - b / 2, r["cy"] + b / 2, r["cy"] + b / 2, r["cy"] - b / 2], color=col, lw=2,
                    label=lab)
        a1.autoscale(); a1.set_aspect("equal"); a1.axis("off")
        if L:
            a1.set_title("Algonquin, cửa sổ 10 km: cell đất xanh lá, hồ xám", loc="left", fontsize=10)
            a1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=2, fontsize=8)
        for (s, name, _), col in zip(SITES, (CAT[1], CAT[0], CAT[2])):
            rr = data[s]
            a2.scatter([100 * r["share"] for r in rr], [r["p90"] for r in rr], s=18, color=col, alpha=0.75, linewidths=0,
                       label=name)
            c = next(r for r in rr if r["chosen"])
            a2.scatter([100 * c["share"]], [c["p90"]], s=110, facecolors="none", edgecolors=col, linewidths=2)
        a2.axvspan(10, 35, color=GRID, alpha=0.6, lw=0)
        a2.grid(True, color=GRID, lw=0.6); a2.set_axisbelow(True)
        if L:
            a2.set_xlabel("phần cell hồ trong hộp (%)"); a2.set_ylabel("độ vòng p90 của phần đất liền lớn nhất")
            a2.set_title("Mọi vị trí hộp 0,5 km một bước; vòng tròn là hộp đã chọn, nền xám là dải 10–35 % của quy tắc",
                         loc="left", fontsize=10)
            a2.legend(loc="upper left", fontsize=8)
        else:
            a2.set_xticklabels([]); a2.set_yticklabels([])
        save(fig, "rv2-boxes", L)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(FIG, exist_ok=True)
    res = [check(s, b) for s, _, b in SITES]
    json.dump(res, open(f"{OUT}/maps.json", "w"), indent=1, ensure_ascii=False)
    for r in res:
        print(json.dumps(r, ensure_ascii=False))
    figures()
    print("figures ok")
