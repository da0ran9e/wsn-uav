"""A forest map for mission.py (chatlog items 444-447): land cells, clusters and nodes of a window of paper/j1/analysis/osm_park.py.

    SIGDROP_R=105 python3 uav-l2/tools/forest_map.py MAP_DIR WORK [--box 6] [--at X,Y] [--spacing 35] [--seed 1] [--vd 1.5] [--dl 10]
                                                     [--fig PNG]
    SIGDROP_R=105 python3 uav-l2/tools/forest_map.py MAP_DIR WORK --domain [...]
    SIGDROP_R=105 python3 uav-l2/tools/forest_map.py MAP_DIR WORK --domain --place disc --strong 0.05 [--kappa 0.7] [--clusters K]

MAP_DIR is paper/j1/maps-forest/<site> holding mask.npz (osm_park.py --mask). The cell radius is map_gen.R, set through the
environment variable SIGDROP_R (uav-l2/tools/g2g_forest.py chooses it from the channel and the density). Steps:
  1 map_gen's pointy-top lattice over the window. A 10 m pixel is a hole if WorldCover calls it water or herbaceous wetland, if it
    lies in OSM water, or in open OSM wetland that WorldCover does not call trees. A cell with at least half of its pixels in the
    AOI is land when fewer than half of those are holes, a lake otherwise; cells cut by the window edge are dropped;
  2 a box of --box km (0: the whole window) centred --at X,Y km from the window centre, or, without --at, the position on a 0.5 km
    step whose largest connected set of land cells has the most edges with lake cells, among those with 10-35 % lake cells
    (lake cells / (those land cells + lake cells); else among all); the domain is that largest connected set of land cells (the
    pieces left out, islands or land joined only outside the box, are reported);
    --domain instead (chatlog 457): MAP_DIR/domain.npz of forest_domain.py, a domain bounded by ridges, shores and the protected
    area on a 25 m grid; the land cells with at least half of their land pixels in it, the largest connected set of them (the
    pieces left out are reported); the lake cells are those whose centre lies in the convex hull of the domain cells;
  3 clusters by partition.partition with the cap of 2.08 km^2 (CONTEXT item 9) in cells, floor(2.08e6 / cell area);
  4 nodes: round(land area of the domain / spacing^2), each on a land pixel of a domain cell drawn uniformly (so never on water
    or wetland), jittered within the pixel; obs, cpu ~ U[0,1), comm ~ U(0,1] as map_gen;
    --place disc (chatlog 459): near-even spacing, a draw closer than --kappa x spacing to a node placed before is drawn again
    (random sequential adsorption); then the mesh is made intact over reliable links (g2g_forest.link_range, PRR 0.9 at the
    mean path loss): relays where a cell's nodes split or a cell joins no other, dropping pieces of land no relay can bridge
    (repair);
    --strong q (chatlog 460): two classes of device, a strong one (larger battery, stronger MCU, LoRa) with probability q, with a
    capability index in (0.5, 1], a normal one in (0, 0.5]; obs = cpu = comm = index^(1/3), so that deploy-bin's score is the
    index; nodes files get a column cap. Step 3 then comes after the nodes: --clusters K (default as step 3) clusters of at most
    ceil(cells / K) cells, the medoids only on cells holding a strong node (partition.partition with cand), and the CH of each
    cluster is the strongest strong node of its medoid cell (ch.csv);
  5 the BS 1 km south of the domain (restructure.bs_point);
  6 sky.csv: each domain cell's share of pixels open to the sky (WorldCover open land, water or herbaceous wetland, OSM water, or
    open OSM wetland that WorldCover does not call trees): where a solar-powered AI node can stand (the candidates of (P0),
    paper/j1/P0-INSIGHTS-vi.md M5).
Writes what mission.py's map stage writes (domain-cells.csv, clusters.csv, cK-cells.csv, cK-nodesin.csv, map.json; map.json also has
R and the G2G channel of g2g_forest.channel: PL at 1 m with the installation loss, exponent, sigma, and the gateway-pair channel
separation d_floor) and forest.json (site, box, the pieces left out, lake share, detour of multi-hop paths; with --domain the
domain's scores from forest_domain.py and the land / convex hull area of the domain cells). --fig: the cells, no
text: land cells coloured by cluster (adjacent clusters in different colours), lake cells blue, land left out grey, the BS a
black triangle.
"""
import argparse, json, math, os, random
from collections import deque
import numpy as np

from scipy.spatial import ConvexHull

from map_gen import AREA, NB, R, cell_at, centre, corners
from partition import partition
from restructure import bs_point
from g2g_forest import channel, d_floor, link_range

CAP_M2 = 2.08e6


def cells_of(x, y):
    """map_gen.cell_at for arrays."""
    q, r = (math.sqrt(3) / 3 * x - y / 3) / R, (2 / 3 * y) / R
    s = -q - r
    rq, rr, rs = np.round(q), np.round(r), np.round(s)
    dq, dr, ds = np.abs(rq - q), np.abs(rr - r), np.abs(rs - s)
    a, b = (dq > dr) & (dq > ds), ~((dq > dr) & (dq > ds)) & (dr > ds)
    rq = np.where(a, -rr - rs, rq)
    rr = np.where(b, -rq - rs, rr)
    return rq.astype(int), rr.astype(int)


def components(cells):
    left, out = set(cells), []
    while left:
        s = left.pop(); comp, dq = [s], deque([s])
        while dq:
            h = dq.popleft()
            for d in NB:
                n = (h[0] + d[0], h[1] + d[1])
                if n in left: left.remove(n); comp.append(n); dq.append(n)
        out.append(comp)
    return sorted(out, key=len, reverse=True)


def figure(path, owner, lakes, left, bsp):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    from map_gen import corners
    cat = ["#1baf7a", "#eda100", "#e34948", "#8e5ad6", "#52514e", "#7a4a12", "#d16ba5", "#9bbb59", "#c97b2a", "#2f6b4f",
           "#b07aa1", "#8c8c3c"]   # no blue: lakes are blue
    fig, ax = plt.subplots(figsize=(7, 7), dpi=150)
    for cells, col in ((list(lakes), "#3987e5"), (list(left), "#c9c7c2")):
        ax.add_collection(PolyCollection([corners(h) for h in cells], facecolors=col, edgecolors="white", linewidths=0.2))
    adj = {}   # clusters that share a cell edge get different colours (greedy): 13 clusters and 12 colours repeated one
    for h, c in owner.items():
        for d in NB:
            o = owner.get((h[0] + d[0], h[1] + d[1]))
            if o is not None and o != c:
                adj.setdefault(c, set()).add(o)
    col = {}
    for c in sorted(set(owner.values())):
        col[c] = next(k for k in range(len(cat)) if all(col.get(o) != k for o in adj.get(c, ())))
    hs = sorted(owner)
    ax.add_collection(PolyCollection([corners(h) for h in hs], facecolors=[cat[col[owner[h]]] for h in hs],
                                     edgecolors="white", linewidths=0.2))
    ax.plot(*bsp, "^", color="k", ms=7)
    ax.autoscale(); ax.set_aspect("equal"); ax.axis("off")
    fig.savefig(path, bbox_inches="tight", pad_inches=0.02); plt.close(fig)


def repair(nodes, pix, rl, rng, strong):
    """--place disc: relays until the mesh is intact over reliable links (<= rl): every cell's nodes connected through nodes of
    that cell, and all nodes one connected graph. For each break, the two closest nodes across it; a relay on the land pixel of
    the cell (pix: cell -> pixel centres) nearest their midpoint that reaches both; a piece no pixel can bridge is dropped.
    Returns the nodes (ids renumbered), the relays added and the nodes dropped."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    added = dropped = 0
    while True:
        xy = np.array([(v[1], v[2]) for v in nodes])
        cell = [(v[3], v[4]) for v in nodes]
        P = np.array(sorted(cKDTree(xy).query_pairs(rl))).reshape(-1, 2)
        same = np.array([cell[a] == cell[b] for a, b in P], dtype=bool)
        N = len(nodes)
        _, lab = connected_components(coo_matrix((np.ones(same.sum()), (P[same, 0], P[same, 1])), shape=(N, N)), directed=False)
        _, glob = connected_components(coo_matrix((np.ones(len(P)), (P[:, 0], P[:, 1])), shape=(N, N)), directed=False)
        main = np.argmax(np.bincount(glob))
        by = {}
        for j, h in enumerate(cell):
            by.setdefault(h, []).append(j)
        brk = next(((h, J) for h, J in sorted(by.items()) if len({lab[j] for j in J}) > 1), None)
        if brk:   # a split cell: its smallest piece against the rest of the cell
            h, J = brk
            pieces = {}
            for j in J:
                pieces.setdefault(lab[j], []).append(j)
            S = min(pieces.values(), key=len)
            T = [j for j in J if j not in S]
        else:     # a cell joined to no other: against the main component
            S = next((J for J in by.values() if glob[J[0]] != main), None)
            if S is None:
                return [(i,) + v[1:] for i, v in enumerate(nodes)], added, dropped
            T = list(np.flatnonzero(glob == main))
        D = np.linalg.norm(xy[S][:, None] - xy[T][None], axis=2)
        a, b = np.unravel_index(np.argmin(D), D.shape)
        u, v = xy[S[a]], xy[T[b]]
        hs = [cell[S[a]]] if brk else list(dict.fromkeys([cell[S[a]], cell[T[b]]]))   # a split cell is mended inside itself
        cand = np.concatenate([pix[h] for h in hs])
        home = [h for h in hs for _ in range(len(pix[h]))]
        ok = (np.linalg.norm(cand - u, axis=1) <= rl) & (np.linalg.norm(cand - v, axis=1) <= rl)
        if ok.any():
            i = np.flatnonzero(ok)[np.argmin(np.linalg.norm(cand[ok] - (u + v) / 2, axis=1))]
            k = (0.5 if rng.random() < strong else 0.0) + (1 - rng.random()) / 2
            nodes.append((N, float(cand[i][0]), float(cand[i][1])) + home[i] +
                         ((k ** (1 / 3),) * 3 + (k,) if strong else (rng.random(), rng.random(), 1 - rng.random())))
            added += 1
        else:
            gone = set(S)
            nodes = [w for j, w in enumerate(nodes) if j not in gone]
            dropped += len(gone)


def build(map_dir, work, box=0.0, at="", spacing=35.0, seed=1, vd=1.5, dl=10.0, bs="south", fig="", use_domain=False,
          place="uniform", kappa=0.7, strong=0.0, clusters=0):
    m = np.load(f"{map_dir}/mask.npz")
    shape, half, step = tuple(m["shape"]), float(m["half"]), float(m["step"])
    unpack = lambda k: np.unpackbits(m[k])[:shape[0] * shape[1]].reshape(shape).astype(bool)
    lc, aoi, ow, om = m["lc"], unpack("aoi"), unpack("osm_water"), unpack("osm_marsh")
    g = np.arange(-half + step / 2, half, step)
    PX, PY = np.meshgrid(g, g)
    hole = np.isin(lc, (80, 90)) | ow | (om & ~np.isin(lc, (10, 95)))
    Q, Rr = cells_of(PX.ravel(), PY.ravel())
    keys = Q * 100000 + Rr
    uk, inv, npx = np.unique(keys, return_inverse=True, return_counts=True)
    n_aoi = np.bincount(inv, weights=aoi.ravel(), minlength=len(uk))
    n_hole = np.bincount(inv, weights=(hole & aoi).ravel(), minlength=len(uk))
    full = AREA / step ** 2
    hexes = [(int(round(k / 100000)), int(k - round(k / 100000) * 100000)) for k in uk]   # |r| < 5e4
    ok = (npx >= 0.5 * full) & (n_aoi >= 0.5 * npx)
    land = {h for h, o, na, nh in zip(hexes, ok, n_aoi, n_hole) if o and nh < 0.5 * na}
    lake = {h for h, o, na, nh in zip(hexes, ok, n_aoi, n_hole) if o and nh >= 0.5 * na}

    # 2 the box and the domain
    def in_box(h, cx, cy, b):
        x, y = centre(h)
        return abs(x - cx) <= b / 2 and abs(y - cy) <= b / 2
    b = box * 1000 if box else 2 * half
    if use_domain:
        d = np.load(f"{map_dir}/domain.npz")
        D, dh, ds = d["domain"], float(d["half"]), float(d["step"])
        iy = np.clip(((PY + dh) / ds).astype(int), 0, D.shape[0] - 1)
        ix = np.clip(((PX + dh) / ds).astype(int), 0, D.shape[1] - 1)
        landpx = aoi & ~hole
        n_land = np.bincount(inv, weights=landpx.ravel(), minlength=len(uk))
        n_in = np.bincount(inv, weights=(landpx & D[iy, ix]).ravel(), minlength=len(uk))
        comps = components([h for h, nl, ni in zip(hexes, n_land, n_in) if h in land and ni >= 0.5 * nl])
        domain = set(comps[0])
        hull = ConvexHull(np.array([c for h in domain for c in corners(h)]))
        lakes_in = {h for h in lake if np.all(hull.equations[:, :2] @ centre(h) + hull.equations[:, 2] <= 1e-9)}
        cx, cy = np.mean([centre(h) for h in domain], axis=0)
        dscore = dict(json.loads(str(d["score"])), convexity_cells=round(len(domain) * AREA / hull.volume, 3))
    elif at:
        cx, cy = (1000 * float(v) for v in at.split(","))
    elif box:
        best = None
        for cx in np.arange(-half + b / 2, half - b / 2 + 1, 500.0):
            for cy in np.arange(-half + b / 2, half - b / 2 + 1, 500.0):
                L = [h for h in land if in_box(h, cx, cy, b)]
                K = {h for h in lake if in_box(h, cx, cy, b)}
                if not L: continue
                D = components(L)[0]   # the domain this box would give
                edges = sum(1 for h in D for d in NB if (h[0] + d[0], h[1] + d[1]) in K)
                share = len(K) / (len(D) + len(K))
                key = (0.10 <= share <= 0.35, edges)
                if best is None or key > best[0]: best = (key, cx, cy, share)
        _, cx, cy, _ = best
    else:
        cx, cy = 0.0, 0.0
    if not use_domain:
        L = [h for h in land if in_box(h, cx, cy, b)]
        comps = components(L)
        domain = set(comps[0])
        lakes_in = {h for h in lake if in_box(h, cx, cy, b)}

    # 3 clusters (with --strong after the nodes)
    cap = math.floor(CAP_M2 / AREA)
    if not strong:
        owner, med, it, over = partition(domain, cap, random.Random(seed))

    # 4 nodes on land pixels of the domain cells
    rng = random.Random(seed)
    dom_pix = np.flatnonzero(aoi.ravel() & ~hole.ravel() & np.isin(keys, [h[0] * 100000 + h[1] for h in domain]))
    count = round(len(dom_pix) * step ** 2 / spacing ** 2)
    nodes, near, dmin, draws = [], {}, kappa * spacing, 0
    while len(nodes) < count:
        draws += 1
        assert draws < 100 * count, "--kappa too large for this spacing: the nodes do not fit"
        i = dom_pix[rng.randrange(len(dom_pix))]
        x, y = PX.ravel()[i] + rng.uniform(-step / 2, step / 2), PY.ravel()[i] + rng.uniform(-step / 2, step / 2)
        h = cell_at(x, y)
        if h not in domain: continue
        if place == "disc":
            g = (math.floor(x / dmin), math.floor(y / dmin))
            if any(math.hypot(x - u, y - v) < dmin for a in (-1, 0, 1) for b in (-1, 0, 1)
                   for u, v in near.get((g[0] + a, g[1] + b), ())):
                continue
            near.setdefault(g, []).append((x, y))
        if strong:
            c = (0.5 if rng.random() < strong else 0.0) + (1 - rng.random()) / 2
            nodes.append((len(nodes), x, y, h[0], h[1], c ** (1 / 3), c ** (1 / 3), c ** (1 / 3), c))
        else:
            obs, cpu, comm = rng.random(), rng.random(), 1 - rng.random()
            nodes.append((len(nodes), x, y, h[0], h[1], obs, cpu, comm))
    relays = dropped = 0
    if place == "disc":   # the mesh must not break (chatlog 459)
        pix = {}
        for i in dom_pix:
            pix.setdefault(cell_at(PX.ravel()[i], PY.ravel()[i]), []).append((PX.ravel()[i], PY.ravel()[i]))
        pix = {h: np.array(v) for h, v in pix.items()}
        nodes, relays, dropped = repair(nodes, pix, link_range(*channel(vd, dl)[:2]), rng, strong)
    if strong:   # 4b the BS picks the CHs among the strong nodes (chatlog 459-460)
        n_cl = clusters or math.ceil(len(domain) / cap)
        cap = math.ceil(len(domain) / n_cl)
        cand = {(v[3], v[4]) for v in nodes if v[8] > 0.5}
        owner, med, it, over = partition(domain, cap, random.Random(seed), cand=cand, k=n_cl)
        chs = [max((v for v in nodes if (v[3], v[4]) == m and v[8] > 0.5), key=lambda v: (v[8], -v[0])) for m in med]

    # 5 files
    os.makedirs(work, exist_ok=True)
    sky_px = (np.isin(lc, (20, 30, 40, 60, 100, 80, 90)) | ow | (om & ~np.isin(lc, (10, 95)))) & aoi   # as the hole rule
    n_sky = np.bincount(inv, weights=sky_px.ravel(), minlength=len(uk))
    sky = {h: ns / na for h, na, ns in zip(hexes, n_aoi, n_sky) if h in domain}
    with open(f"{work}/sky.csv", "w") as f:
        f.write("q,r,sky\n" + "".join(f"{h[0]},{h[1]},{sky[h]:.3f}\n" for h in sorted(domain)))
    with open(f"{work}/domain-cells.csv", "w") as f:
        f.write("q,r,cx,cy,type\n")
        for h in sorted(domain | lakes_in):
            f.write(f"{h[0]},{h[1]},{centre(h)[0]:.3f},{centre(h)[1]:.3f},{'land' if h in domain else 'lake'}\n")
    with open(f"{work}/clusters.csv", "w") as f:
        f.write("q,r,cluster\n" + "".join(f"{h[0]},{h[1]},{owner[h] + 1}\n" for h in sorted(owner)))
    for k in sorted(set(owner.values())):
        with open(f"{work}/c{k + 1}-cells.csv", "w") as f:
            f.write("q,r\n" + "".join(f"{q},{r}\n" for (q, r), c in sorted(owner.items()) if c == k))
        with open(f"{work}/c{k + 1}-nodesin.csv", "w") as f:
            f.write("x,y,q,r,obs,cpu,comm" + (",cap" if strong else "") + "\n")
            for v in nodes:
                if owner[(v[3], v[4])] == k:
                    f.write(f"{v[1]:.3f},{v[2]:.3f},{v[3]},{v[4]},{v[5]:.6g},{v[6]:.6g},{v[7]:.6g}" +
                            (f",{v[8]:.6g}" if strong else "") + "\n")
    if strong:
        with open(f"{work}/ch.csv", "w") as f:
            f.write("cluster,x,y,q,r,cap\n" + "".join(f"{i + 1},{v[1]:.3f},{v[2]:.3f},{v[3]},{v[4]},{v[8]:.6g}\n"
                                                      for i, v in enumerate(chs)))
    pl0, n, sg = channel(vd, dl)
    bsp = bs_point(domain, bs)
    new = dict(place=place, kappa=kappa, spacing=spacing, strong=strong, draws=draws, relays=relays, dropped=dropped) \
        if (strong or place != "uniform") else {}
    json.dump(dict(clusters=len(med), cells=len(domain), nodes=len(nodes), bs=bsp, over=over, R=R,
                   channel=dict(vd=vd, dl=dl, pl0=round(pl0, 3), n=round(n, 4), sigma=sg, pair_sep=round(d_floor(pl0, n))), **new),
              open(f"{work}/map.json", "w"))
    left = [len(c) for c in comps[1:]]
    # detour of multi-hop paths: hops over domain cells / hex distance, pairs at least 1 km apart, 40 sources
    hexd = lambda u, v: (abs(u[0] - v[0]) + abs(u[1] - v[1]) + abs(u[0] + u[1] - v[0] - v[1])) // 2
    ratio, dl_ = [], sorted(domain)
    for s0 in random.Random(1).sample(dl_, min(40, len(dl_))):
        dist, dq = {s0: 0}, deque([s0])
        while dq:
            h = dq.popleft()
            for d in NB:
                n2 = (h[0] + d[0], h[1] + d[1])
                if n2 in domain and n2 not in dist: dist[n2] = dist[h] + 1; dq.append(n2)
        ratio += [dist[v] / hexd(s0, v) for v in dl_ if math.dist(centre(s0), centre(v)) >= 1000]
    json.dump(dict(site=os.path.basename(os.path.normpath(map_dir)), R=R, box_km=None if use_domain else b / 1000,
                   centre_m=[round(cx), round(cy)],
                   land_cells=len(domain), lake_cells=len(lakes_in), cap_cells=cap, spacing=spacing, seed=seed,
                   lake_share=round(len(lakes_in) / (len(domain) + len(lakes_in)), 3),
                   detour_median=round(float(np.median(ratio)), 3), detour_p90=round(float(np.percentile(ratio, 90)), 3),
                   left_out_pieces=len(left), left_out_cells=sum(left), **(dict(domain=dscore) if use_domain else {})),
              open(f"{work}/forest.json", "w"), indent=1)
    if fig:
        figure(fig, owner, lakes_in, {h for c in comps[1:] for h in c}, bsp)
    sizes = [sum(1 for c in owner.values() if c == i) for i in range(len(med))]
    where = f"terrain domain (land / hull {dscore['convexity_cells']})" if use_domain else f"box {b / 1000:g} km"
    print(f"forest map {os.path.basename(os.path.normpath(map_dir))}: R {R:g} m, {where} at {cx:.0f},{cy:.0f} m, "
          f"{len(domain)} land cells (+{len(lakes_in)} lake), {sum(left)} land cells left out in {len(left)} pieces, "
          f"{len(nodes)} nodes, {len(med)} clusters (cap {cap}) {sizes}, BS {bsp[0]:.0f},{bsp[1]:.0f}, "
          f"detour p90 {np.percentile(ratio, 90):.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("map_dir"); ap.add_argument("work")
    ap.add_argument("--box", type=float, default=0.0); ap.add_argument("--at", default="")
    ap.add_argument("--spacing", type=float, default=35.0); ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--vd", type=float, default=1.5); ap.add_argument("--dl", type=float, default=10.0)
    ap.add_argument("--fig", default="")
    ap.add_argument("--domain", action="store_true", help="the domain of MAP_DIR/domain.npz (forest_domain.py), not a box")
    ap.add_argument("--place", choices=("uniform", "disc"), default="uniform")
    ap.add_argument("--kappa", type=float, default=0.7, help="--place disc: least distance between nodes / spacing")
    ap.add_argument("--strong", type=float, default=0.0, help="share of strong nodes, the CH candidates (0: old attributes)")
    ap.add_argument("--clusters", type=int, default=0, help="--strong: number of clusters (default: from the 2.08 km2 cap)")
    a = ap.parse_args()
    build(a.map_dir, a.work, a.box, a.at, a.spacing, a.seed, a.vd, a.dl, fig=a.fig, use_domain=a.domain, place=a.place,
          kappa=a.kappa, strong=a.strong, clusters=a.clusters)
