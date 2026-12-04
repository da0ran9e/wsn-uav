"""Review step 2, the ground network as deployed on the forest maps (chatlog 457, paper/j1/REVIEW-vi.md section 2): checks and figures.

    SIGDROP_R=105 python3 paper/j1/analysis/review_deploy_1204.py FOREST_DIR OUT_DIR [FIG_DIR]

FOREST_DIR holds dom-<site> (uav-l2/tools/forest_map.py --domain --seed 1). Per site:
  devices   density on land, nearest-neighbour distance, devices per cell, the largest gap (distance from a land pixel of the
            domain to the nearest device), neighbours within R_L = 106 m;
  cameras   30 % of the devices drawn as p0_tsch.py does (seed 1); the land within 12 m of a camera (the PIR range for a person in
            Arora et al. 2005, a full circle, so an upper bound) and the cameras a straight walk passes within 12 m of, per km;
  features  streams computed from the elevation (forest_domain.units, 0.5 km²) and OSM trails inside the domain: length, and the
            share of land and of devices within 50 m of them;
  BS        the CH of every cluster at its centre cell (least eccentricity in cell hops, as p0_deploy.py), its distance to the BS
            of forest_map.py (1 km south of the domain) and to the land cell that minimises the largest distance (a BS inside).
Writes OUT_DIR/deploy.json and prints it; figures (each without text and -labelled) in FIG_DIR (default paper/j1/figures):
rv5-deploy-zoom (the 1 km square of each map with the most land cells: devices, cameras, cells, streams, trails, lakes) and rv6-lora-reach (the domains,
the CHs, the BS and circles of 0.86 and 2.05 km, the LoRa ranges measured in dense and sparse forest by Ojo et al. 2021).
"""
import collections, csv, json, math, os, sys
from collections import deque

os.environ.setdefault("SIGDROP_R", "105")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(f"{HERE}/../../..")
sys.path[:0] = [f"{ROOT}/uav-l2/tools"]
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from map_gen import AREA, NB, centre, corners
import forest_domain as FD

FW, OUT = sys.argv[1], sys.argv[2]
FIG = sys.argv[3] if len(sys.argv) > 3 else f"{ROOT}/paper/j1/figures"
SITES = [("kego", "kego-w20", "Kẻ Gỗ"), ("algonquin", "algonquin-w20", "Algonquin"), ("bausau", "bausau", "Bàu Sấu")]
R_L, PIR, NEAR, CAM = 106.0, 12.0, 50.0, 0.3
LORA = (860.0, 2050.0)   # Ojo et al. 2021, dense and sparse forest [web]


def load(site):
    W = f"{FW}/dom-{site}"
    own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
    lakes = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{W}/domain-cells.csv")) if r["type"] == "lake"]
    dev = np.array([(float(r["x"]), float(r["y"])) for k in sorted(set(own.values()))
                    for r in csv.DictReader(open(f"{W}/c{k}-nodesin.csv"))])
    return own, lakes, dev, json.load(open(f"{W}/map.json"))


def ch_cells(own):
    """The centre cell of every cluster: least eccentricity in hops inside the cluster, then least total hops."""
    out = {}
    for k in sorted(set(own.values())):
        cells = {h for h, c in own.items() if c == k}
        best = None
        for s in cells:
            dist, dq = {s: 0}, deque([s])
            while dq:
                h = dq.popleft()
                for d in NB:
                    n2 = (h[0] + d[0], h[1] + d[1])
                    if n2 in cells and n2 not in dist:
                        dist[n2] = dist[h] + 1
                        dq.append(n2)
            key = (max(dist.values()), sum(dist.values()), s)
            if best is None or key < best[0]:
                best = (key, s)
        out[k] = best[1]
    return out


def features(md, own):
    """Stream cells (25 m, from the elevation) and OSM trail points, and a 25 m mask of the domain's cells."""
    water, aoi, XX, YY, half, lat0, lon0 = FD.masks(f"{ROOT}/paper/j1/maps-forest/{md}")
    elev = FD.dem(f"{ROOT}/paper/j1/maps-forest/{md}", "", XX, YY, lat0, lon0)
    _, acc = FD.units(elev, water, 0.5)
    stream = (acc >= 0.5) & ~water
    from forest_map import cells_of
    q, r = cells_of(XX.ravel(), YY.ravel())
    keys = set(h[0] * 100000 + h[1] for h in own)
    dom = np.isin(q * 100000 + r, list(keys)).reshape(XX.shape) & ~water
    trails = []
    for f in json.load(open(f"{ROOT}/paper/j1/maps-forest/{md}/trails.geojson"))["features"]:
        g = f["geometry"]
        for line in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
            for (x0, y0), (x1, y1) in zip(line[:-1], line[1:]):
                n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 5))
                trails += [(x0 + (x1 - x0) * t / n, y0 + (y1 - y0) * t / n) for t in range(n + 1)]
    return stream, dom, XX, YY, np.array(trails) if trails else np.zeros((0, 2))


def check(site, md):
    own, lakes, dev, mj = load(site)
    N, land_km2 = len(dev), len(own) * AREA / 1e6
    tree = cKDTree(dev)
    nn = tree.query(dev, k=2)[0][:, 1]
    per = collections.Counter()
    from forest_map import cells_of
    q, r = cells_of(dev[:, 0], dev[:, 1])
    per.update(zip(q.tolist(), r.tolist()))
    cnt = np.array([per[h] for h in own])
    nbr = np.array([len(v) - 1 for v in tree.query_ball_point(dev, R_L)])
    stream, dom, XX, YY, trails = features(md, own)
    pts = np.column_stack([XX[dom], YY[dom]])
    gap = tree.query(pts)[0]
    cam = np.random.default_rng(1).random(N) < CAM
    ctree = cKDTree(dev[cam])
    seen = ctree.query(pts)[0] <= PIR
    sx = np.column_stack([XX[stream & dom], YY[stream & dom]])
    near_s_land = cKDTree(sx).query(pts)[0] <= NEAR if len(sx) else np.zeros(len(pts), bool)
    near_s_dev = cKDTree(sx).query(dev)[0] <= NEAR if len(sx) else np.zeros(N, bool)
    near_t_land = cKDTree(trails).query(pts)[0] <= NEAR if len(trails) else np.zeros(len(pts), bool)
    near_t_dev = cKDTree(trails).query(dev)[0] <= NEAR if len(trails) else np.zeros(N, bool)
    in_dom_trail = trails[np.isin(np.array([a * 100000 + b for a, b in zip(*cells_of(trails[:, 0], trails[:, 1]))]),
                                  [h[0] * 100000 + h[1] for h in own])] if len(trails) else trails
    chs = ch_cells(own)
    bs = np.array(mj["bs"])
    dch = np.array([math.dist(centre(h), bs) for h in chs.values()])
    C = np.array([centre(h) for h in chs.values()])
    L = np.array([centre(h) for h in own])
    far = np.max(np.linalg.norm(L[:, None, :] - C[None, :, :], axis=2), axis=1)
    inside = L[np.argmin(far)]
    din = np.linalg.norm(C - inside, axis=1)
    return dict(site=site, devices=N, land_km2=round(land_km2, 2), density=round(N / land_km2),
                nn_m=dict(p5=round(float(np.percentile(nn, 5)), 1), median=round(float(np.median(nn)), 1),
                          p95=round(float(np.percentile(nn, 95)), 1), under5_share=round(float((nn < 5).mean()), 3)),
                per_cell=dict(min=int(cnt.min()), median=float(np.median(cnt)), max=int(cnt.max()),
                              cv=round(float(cnt.std() / cnt.mean()), 3)),
                gap_m=dict(p99=round(float(np.percentile(gap, 99)), 1), max=round(float(gap.max()), 1)),
                neighbours_RL=dict(min=int(nbr.min()), median=float(np.median(nbr)), under5=int((nbr < 5).sum())),
                cameras=int(cam.sum()), camera_density=round(cam.sum() / land_km2),
                land_within_pir=round(float(seen.mean()), 4),
                cameras_per_km_walked=round(cam.sum() / land_km2 * 2 * PIR / 1000, 1),
                stream_km=round((stream & dom).sum() * 25 / 1000, 1),
                trail_km=round(len(in_dom_trail) * 5 / 1000, 1),
                near_stream=dict(land=round(float(near_s_land.mean()), 3), devices=round(float(near_s_dev.mean()), 3)),
                near_trail=dict(land=round(float(near_t_land.mean()), 3), devices=round(float(near_t_dev.mean()), 3)),
                ch_bs_km=dict(min=round(dch.min() / 1e3, 2), median=round(float(np.median(dch)) / 1e3, 2), max=round(dch.max() / 1e3, 2),
                              within_860=int((dch <= LORA[0]).sum()), within_2050=int((dch <= LORA[1]).sum())),
                inside_bs=[round(float(v)) for v in inside],
                ch_inside_km=dict(median=round(float(np.median(din)) / 1e3, 2), max=round(float(din.max()) / 1e3, 2),
                                  within_860=int((din <= LORA[0]).sum()), within_2050=int((din <= LORA[1]).sum())),
                clusters=len(chs))


def figures(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection, LineCollection
    INK, INK2, SURF, LAKE, CELL = "#191919", "#666666", "#ffffff", "#e4e4e4", "#bdbdbd"
    BLUE, ORANGE, BROWN, GREEN = "#257de0", "#f47230", "#8c5a2b", "#00b894"
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})

    def save(fig, name, L):
        fig.savefig(f"{FIG}/{name}{'-labelled' if L else ''}.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)

    # rv5: a 1 km square around the land cell with the most land cells in its square
    for L in (False, True):
        fig, axs = plt.subplots(1, 3, figsize=(15, 5.2))
        for ax, (site, md, name) in zip(axs, SITES):
            own, lakes, dev, mj = load(site)
            stream, dom, XX, YY, trails = features(md, own)
            P = np.array([centre(h) for h in own])
            c = P[np.argmax([(np.abs(P - p).max(axis=1) <= 500).sum() for p in P])]
            box = lambda xy: (np.abs(xy[:, 0] - c[0]) <= 500) & (np.abs(xy[:, 1] - c[1]) <= 500)
            ax.add_collection(PolyCollection([corners(h) for h in lakes if box(np.array([centre(h)]))[0]], facecolors=LAKE,
                                             edgecolors=SURF, linewidths=0.3))
            ax.add_collection(PolyCollection([corners(h) for h in own if box(np.array([centre(h)]))[0]], facecolors="none",
                                             edgecolors=CELL, linewidths=0.6))
            s = np.column_stack([XX[stream], YY[stream]])
            s = s[box(s)]
            ax.scatter(s[:, 0], s[:, 1], s=2.5, color=BLUE, marker="s", linewidths=0)
            if len(trails):
                t = trails[box(trails)]
                ax.scatter(t[:, 0], t[:, 1], s=1.5, color=BROWN, linewidths=0)
            cam = np.random.default_rng(1).random(len(dev)) < CAM
            d = box(dev)
            ax.scatter(dev[d & ~cam, 0], dev[d & ~cam, 1], s=5, color=INK2, linewidths=0)
            ax.scatter(dev[d & cam, 0], dev[d & cam, 1], s=9, color=ORANGE, linewidths=0)
            ax.set_xlim(c[0] - 500, c[0] + 500); ax.set_ylim(c[1] - 500, c[1] + 500); ax.set_aspect("equal")
            ax.set_xticks([]); ax.set_yticks([])
            for sp in ax.spines.values():
                sp.set_color(CELL)
            if L:
                ax.set_title(f"{name}: ô 1 km nhiều đất nhất", loc="left", fontsize=10)
        if L:
            fig.suptitle("Thiết bị (chấm xám), camera (chấm cam), cell (viền xám), suối tính từ độ cao (xanh dương), đường mòn OSM "
                         "(nâu), hồ (xám nhạt)", x=0.02, ha="left", fontsize=10)
        save(fig, "rv5-deploy-zoom", L)

    # rv6: CH distances to the BS against LoRa ranges in forest
    for L in (False, True):
        fig, axs = plt.subplots(1, 3, figsize=(15, 5.8))
        for ax, (site, md, name), r in zip(axs, SITES, res):
            own, lakes, dev, mj = load(site)
            ax.add_collection(PolyCollection([corners(h) for h in lakes], facecolors=LAKE, edgecolors=SURF, linewidths=0.15))
            ax.add_collection(PolyCollection([corners(h) for h in own], facecolors="#cfe6d8", edgecolors=SURF, linewidths=0.15))
            bs = np.array(mj["bs"])
            for rad, ls in zip(LORA, ("-", "--")):
                ax.add_patch(plt.Circle(bs, rad, fill=False, color=INK, lw=1.2, ls=ls))
            C = np.array([centre(h) for h in ch_cells(own).values()])
            ok = np.linalg.norm(C - bs, axis=1) <= LORA[1]
            ax.scatter(C[~ok, 0], C[~ok, 1], s=28, color=INK, zorder=3)
            ax.scatter(C[ok, 0], C[ok, 1], s=28, color=GREEN, zorder=3, edgecolors=INK, linewidths=0.6)
            ax.plot(*bs, "^", color=INK, ms=9)
            ax.plot(*r["inside_bs"], "^", color=SURF, ms=9, markeredgecolor=INK, markeredgewidth=1.2)
            ax.autoscale(); ax.set_aspect("equal"); ax.axis("off")
            if L:
                ax.set_title(f"{name}: CH tới trạm gốc {r['ch_bs_km']['min']}–{r['ch_bs_km']['max']} km", loc="left", fontsize=10)
        if L:
            fig.suptitle("Chấm là CH ở tâm cụm (xanh nếu trong 2,05 km), tam giác đen là trạm gốc hiện tại, tam giác trắng là chỗ đặt trong "
                         "miền gần mọi CH nhất; vòng liền 0,86 km, đứt 2,05 km (LoRa trong rừng rậm và rừng thưa, Ojo 2021)",
                         x=0.02, ha="left", fontsize=10)
        save(fig, "rv6-lora-reach", L)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    res = [check(s, md) for s, md, _ in SITES]
    json.dump(res, open(f"{OUT}/deploy.json", "w"), indent=1, ensure_ascii=False)
    for r in res:
        print(json.dumps(r, ensure_ascii=False))
    figures(res)
    print("figures ok")
