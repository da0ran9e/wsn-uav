"""Node placement and CH selection redone step by step and checked (chatlog 458, paper/j1/REVIEW-vi.md section 2.4).

    SIGDROP_R=105 python3 paper/j1/analysis/review_nodech_1204.py FOREST_DIR OUT_DIR [FIG_DIR]

FOREST_DIR holds dom-<site> (uav-l2/tools/forest_map.py --domain --seed 1 on paper/j1/maps-forest/kego-w20, algonquin-w20,
bausau, then mission.py --phase0, whose deploy stage leaves deploy-bin's roles in c<k>-nodes-s35.csv) and domdep (p0_deploy.py
on each). Every step is redone here from its inputs and compared with those files:
  A placement, forest_map.py step 4: the land pixels of the domain cells, the count, the draws (a pixel uniformly, a point
    uniformly in it, rejected when its cell is not a domain cell); the nodes must come out identical; nodes per cell against
    the counts expected from each cell's land pixels (chi-square per degree of freedom near 1 for independent uniform draws);
  B clusters, partition.partition: the first medoids by farthest-point sampling, the first growth, the iterations, the final
    clusters (identical to clusters.csv), the medoid against the cell of least eccentricity;
  C CL, p0_deploy.py: links planned on the mean path loss (PRR under Rayleigh fading, usable from 0.1, cost 1/PRR); the share
    of device pairs of a cell that are usable direct links and of least-ETX paths with one hop; the CL's distance to the
    centroid of its cell's devices, against deploy-bin's CL (the highest obs x cpu x comm);
  D CH, p0_deploy.py: the cell of least eccentricity in hops inside the cluster, its CL; against deploy-bin's CH (the highest
    score at least chMargin, 300 m by default, from the cluster's outer edge, lakes enclosed by the cluster counting as inside):
    eccentricity, distance to that edge, distance between the two, distance to the BS.
Writes OUT_DIR/nodech.json and prints it; figures (each without text and -labelled) in FIG_DIR (default paper/j1/figures), on
Kẻ Gỗ: n1-placement, n2-clusters, n3-cl, n4-ch.
"""
import collections, csv, heapq, json, math, os, random, sys

os.environ.setdefault("SIGDROP_R", "105")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(f"{HERE}/../../..")
sys.path[:0] = [f"{ROOT}/uav-l2/tools"]
import numpy as np
from scipy.sparse.csgraph import shortest_path
from scipy.spatial import cKDTree
from map_gen import NB, cell_at, centre, corners
from forest_map import cells_of
import partition as PT
import g2g_forest as G

FW, OUT = sys.argv[1], sys.argv[2]
FIG = sys.argv[3] if len(sys.argv) > 3 else f"{ROOT}/paper/j1/figures"
SITES = [("kego", "kego-w20", "Kẻ Gỗ"), ("algonquin", "algonquin-w20", "Algonquin"), ("bausau", "bausau", "Bàu Sấu")]
SPACING, SEED, CAP = 35.0, 1, 72


def mask(md):
    m = np.load(f"{ROOT}/paper/j1/maps-forest/{md}/mask.npz")
    shape, half, step = tuple(m["shape"]), float(m["half"]), float(m["step"])
    unpack = lambda k: np.unpackbits(m[k])[:shape[0] * shape[1]].reshape(shape).astype(bool)
    lc, aoi, ow, om = m["lc"], unpack("aoi"), unpack("osm_water"), unpack("osm_marsh")
    hole = np.isin(lc, (80, 90)) | ow | (om & ~np.isin(lc, (10, 95)))   # forest_map.py step 1
    return aoi, hole, half, step


def load(site):
    """Files of the map and of both role rules; devices in p0_deploy.py's order (clusters in turn, rows of their files)."""
    W = f"{FW}/dom-{site}"
    own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
    lakes = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{W}/domain-cells.csv")) if r["type"] == "lake"]
    dev = []
    for k in sorted(set(own.values())):
        for a, b in zip(csv.DictReader(open(f"{W}/c{k}-nodesin.csv")), csv.DictReader(open(f"{W}/c{k}-nodes-s35.csv"))):
            dev.append(dict(k=k, x=float(a["x"]), y=float(a["y"]), h=(int(a["q"]), int(a["r"])), obs=a["obs"],
                            score=float(b["score"]), edge=float(b["edgeM"]), cl=b["isCL"] == "1", ch=b["isCH"] == "1"))
    margin = {k: json.load(open(f"{W}/c{k}-bearing.json"))["chMargin"] for k in set(own.values())}
    cells = list(csv.DictReader(open(f"{FW}/domdep/dom-{site}-cells.csv")))
    clus = list(csv.DictReader(open(f"{FW}/domdep/dom-{site}-clusters.csv")))
    return dict(own=own, lakes=lakes, dev=dev, margin=margin, cells=cells, clus=clus, mj=json.load(open(f"{W}/map.json")))


def placement(md, domain):
    """forest_map.py step 4 redone, with the rejected draws."""
    aoi, hole, half, step = mask(md)
    g = np.arange(-half + step / 2, half, step)
    PX, PY = np.meshgrid(g, g)
    Q, Rr = cells_of(PX.ravel(), PY.ravel())
    keys = Q * 100000 + Rr
    dom_pix = np.flatnonzero(aoi.ravel() & ~hole.ravel() & np.isin(keys, [h[0] * 100000 + h[1] for h in domain]))
    count = round(len(dom_pix) * step ** 2 / SPACING ** 2)
    rng, nodes, rej = random.Random(SEED), [], []
    px, py = PX.ravel(), PY.ravel()
    while len(nodes) < count:
        i = dom_pix[rng.randrange(len(dom_pix))]
        x, y = px[i] + rng.uniform(-step / 2, step / 2), py[i] + rng.uniform(-step / 2, step / 2)
        h = cell_at(x, y)
        if h not in domain:
            rej.append((x, y))
            continue
        obs, cpu, comm = rng.random(), rng.random(), 1 - rng.random()
        nodes.append((x, y, h, obs))
    kk, cnt = np.unique(keys[dom_pix], return_counts=True)
    exp = dict(zip(kk.tolist(), (cnt * count / len(dom_pix)).tolist()))
    return nodes, rej, exp, len(dom_pix) * step ** 2 / 1e6, (PX, PY, aoi, hole, keys, half, step)


def trace_partition(land, cap, rng):
    """partition.partition, keeping the first medoids, the first growth and the medoid moves."""
    cells = sorted(land)
    k = math.ceil(len(cells) / cap)
    med = [rng.choice(cells)]
    dist = {med[0]: PT.bfs(med[0], land)}
    while len(med) < k:
        far = max(cells, key=lambda h: (min(dist[m][h] for m in med), h))
        med.append(far)
        dist[far] = PT.bfs(far, land)
    init, first, walled, moves = list(med), None, [], []
    for it in range(1, 101):
        owner, size = {}, [0] * k
        heap = [(0, i, m) for i, m in enumerate(med)]
        while heap:
            d, i, h = heapq.heappop(heap)
            if h in owner or size[i] >= cap:
                continue
            owner[h] = i
            size[i] += 1
            for dq, dr in NB:
                n = (h[0] + dq, h[1] + dr)
                if n in land and n not in owner:
                    heapq.heappush(heap, (d + 1, i, n))
        if first is None:
            first = dict(owner)
        left = [h for h in cells if h not in owner]
        walled.append(len(left))
        while left:
            for h in list(left):
                nbrs = {owner[(h[0] + dq, h[1] + dr)] for dq, dr in NB if (h[0] + dq, h[1] + dr) in owner}
                if nbrs:
                    j = min(nbrs, key=lambda j: (size[j], j))
                    owner[h] = j
                    size[j] += 1
                    left.remove(h)
        PT.rebalance(owner, size, cap, land)
        new = []
        for i in range(k):
            mine = [h for h in cells if owner[h] == i]
            sub = set(mine)
            new.append(min(mine, key=lambda c: (sum(PT.bfs(c, sub).values()), c)))
        moves.append(sum(a != b for a, b in zip(new, med)))
        if new == med:
            break
        med = new
        for m in med:
            if m not in dist:
                dist[m] = PT.bfs(m, land)
    return owner, med, it, init, first, walled, moves


def ecc_in(cells):
    """Eccentricity in hops of every cell inside a cluster, and the total hops."""
    out = {}
    for h in cells:
        d = PT.bfs(h, set(cells))
        out[h] = (max(d.values()), sum(d.values()))
    return out


def outer_edges(cells):
    """The cluster's outer edges as deploy-bin draws them (uav-coop region.cc OuterEdges): cell edges between the cluster and
    the cells outside it, holes enclosed by the cluster (a lake inside it) counting as inside."""
    S, segs = set(cells), []
    q0, q1 = min(h[0] for h in S) - 2, max(h[0] for h in S) + 2
    r0, r1 = min(h[1] for h in S) - 2, max(h[1] for h in S) + 2
    seen, st = {(q0, r0)}, [(q0, r0)]
    while st:   # the outside: flood from a corner of the axial box around the cluster
        h = st.pop()
        for d in NB:
            n = (h[0] + d[0], h[1] + d[1])
            if q0 <= n[0] <= q1 and r0 <= n[1] <= r1 and n not in S and n not in seen:
                seen.add(n)
                st.append(n)
    inside = S | {(q, r) for q in range(q0, q1 + 1) for r in range(r0, r1 + 1) if (q, r) not in seen}
    for h in cells:
        C = corners(h)
        for i in range(6):
            a, b = C[i], C[(i + 1) % 6]
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            c = centre(h)
            out = cell_at(c[0] + 2 * (m[0] - c[0]), c[1] + 2 * (m[1] - c[1]))
            if out not in inside:
                segs.append((a, b))
    return segs


def seg_dist(p, segs):
    A, B = np.array([s[0] for s in segs]), np.array([s[1] for s in segs])
    AB, AP = B - A, np.asarray(p) - A
    t = np.clip((AP * AB).sum(1) / (AB * AB).sum(1), 0, 1)
    return float(np.min(np.linalg.norm(A + t[:, None] * AB - np.asarray(p), axis=1)))


def check(site, md):
    D = load(site)
    own, dev = D["own"], D["dev"]
    domain = set(own)
    # A placement
    nodes, rej, exp, land_km2, _ = placement(md, domain)
    files = {(f"{d['x']:.3f}", f"{d['y']:.3f}", d["h"], d["obs"]) for d in dev}
    redo = {(f"{x:.3f}", f"{y:.3f}", h, f"{o:.6g}") for x, y, h, o in nodes}
    per = collections.Counter(n[2][0] * 100000 + n[2][1] for n in nodes)
    chi2 = sum((per.get(k, 0) - e) ** 2 / e for k, e in exp.items())
    A = dict(land_km2=round(land_km2, 3), nodes=len(nodes), per_km2_land=round(len(nodes) / land_km2, 1), draws=len(nodes) + len(rej),
             rejected=len(rej), identical=files == redo, chi2_per_dof=round(chi2 / (len(exp) - 1), 3),
             per_cell_expected=dict(min=round(min(exp.values()), 1), median=round(float(np.median(list(exp.values()))), 1)))
    # B clusters
    owner, med, it, init, first, walled, moves = trace_partition(domain, CAP, random.Random(SEED))
    same = all(owner[h] + 1 == own[h] for h in domain)
    sizes = collections.Counter(own.values())
    med_ecc, cen_same = [], 0
    centre_cell = {}
    for i, m in enumerate(med):
        cells = [h for h in domain if owner[h] == i]
        e = ecc_in(cells)
        c = min(cells, key=lambda h: (e[h][0], e[h][1]))
        centre_cell[i + 1] = c
        med_ecc.append((e[m][0], e[c][0]))
        cen_same += c == m
    B = dict(cells=len(domain), k=len(med), sizes=[min(sizes.values()), max(sizes.values())], iterations=it,
             medoid_moves=moves, walled_first=walled[0], identical=same,
             first_growth_unassigned=len(domain) - len(first), medoid_is_centre=cen_same,
             ecc_medoid_mean=round(float(np.mean([a for a, _ in med_ecc])), 2),
             ecc_centre_mean=round(float(np.mean([b for _, b in med_ecc])), 2))
    # C CL
    ch = D["mj"]["channel"]
    prr = lambda d: np.exp(-10 ** ((G.SENS - G.P_TX + ch["pl0"] + 10 * ch["n"] * np.log10(np.maximum(d, 1.0))) / 10))
    usable_m = 10 ** ((G.P_TX - G.SENS + 10 * math.log10(math.log(10)) - ch["pl0"]) / (10 * ch["n"]))
    xy = np.array([(d["x"], d["y"]) for d in dev])
    by = collections.defaultdict(list)
    for j, d in enumerate(dev):
        by[d["h"]].append(j)
    pairs = usable = direct = 0
    dnew, dold, cnew, cold = [], [], [], []
    rows = {(int(r["q"]), int(r["r"])): r for r in D["cells"]}
    for h, J in by.items():
        P = xy[J]
        dist = np.linalg.norm(P[:, None] - P[None], axis=2)
        p = prr(dist)
        n = len(J)
        off = ~np.eye(n, dtype=bool)
        pairs += off.sum()
        usable += (p[off] >= 0.1).sum()
        C = np.where(p >= 0.1, 1 / p, 0.0)
        np.fill_diagonal(C, 0.0)
        _, pred = shortest_path(C, directed=False, return_predecessors=True)
        direct += sum(pred[i, j] == i for i in range(n) for j in range(n) if i != j)
        g = P.mean(axis=0)
        r = rows[h]
        dnew.append(np.linalg.norm(xy[int(r["cl_new"])] - g))
        dold.append(np.linalg.norm(xy[int(r["cl_old"])] - g))
        cnew.append(np.linalg.norm(xy[int(r["cl_new"])] - np.array(centre(h))))
        cold.append(np.linalg.norm(xy[int(r["cl_old"])] - np.array(centre(h))))
    C_ = dict(usable_range_m=round(usable_m), R_L_m=round(G.link_range(ch["pl0"], ch["n"])), pairs_usable=round(usable / pairs, 4),
              paths_direct=round(direct / pairs, 4), cl_changed=sum(r["cl_old"] != r["cl_new"] for r in D["cells"]),
              cl_to_centroid_m=dict(new_median=round(float(np.median(dnew)), 1), old_median=round(float(np.median(dold)), 1)),
              cl_to_cell_centre_m=dict(new_median=round(float(np.median(cnew)), 1), old_median=round(float(np.median(cold)), 1)),
              etx_mean=dict(new=round(float(np.mean([float(r["etx_new"]) for r in D["cells"]])), 3),
                            old=round(float(np.mean([float(r["etx_old"]) for r in D["cells"]])), 3)))
    # D CH
    bs = np.array(D["mj"]["bs"])
    rowsD = []
    for r in D["clus"]:
        k = int(r["cluster"])
        jn, jo = int(r["ch_new"]), int(r["ch_old"])
        cells = [h for h in domain if own[h] == k]
        segs = outer_edges(cells)
        rowsD.append(dict(k=k, ecc_new=int(r["ecc_new"]), ecc_old=int(r["ecc_old"]), edge_new=seg_dist(xy[jn], segs),
                          edge_old=seg_dist(xy[jo], segs), edge_old_file=dev[jo]["edge"], margin=D["margin"][k],
                          moved=float(r["moved_m"]), bs_new=float(np.linalg.norm(xy[jn] - bs)),
                          bs_old=float(np.linalg.norm(xy[jo] - bs)), new_in_centre=dev[jn]["h"] == centre_cell[k],
                          new_is_cl=int(r["ch_new"]) == int(rows[dev[jn]["h"]]["cl_new"])))
    Dd = dict(ecc_new_mean=round(float(np.mean([r["ecc_new"] for r in rowsD])), 2),
              ecc_old_mean=round(float(np.mean([r["ecc_old"] for r in rowsD])), 2),
              edge_new_m=dict(min=round(min(r["edge_new"] for r in rowsD)), median=round(float(np.median([r["edge_new"] for r in rowsD])))),
              edge_old_m=dict(min=round(min(r["edge_old"] for r in rowsD)), median=round(float(np.median([r["edge_old"] for r in rowsD])))),
              edge_old_matches_file=all(abs(r["edge_old"] - r["edge_old_file"]) < 1.0 for r in rowsD),
              margins=sorted(collections.Counter(r["margin"] for r in rowsD).items()),
              old_meets_margin=all(r["edge_old"] >= r["margin"] - 1.0 for r in rowsD),
              moved_m=dict(median=round(float(np.median([r["moved"] for r in rowsD]))), max=round(max(r["moved"] for r in rowsD))),
              bs_new_km=[round(min(r["bs_new"] for r in rowsD) / 1e3, 2), round(max(r["bs_new"] for r in rowsD) / 1e3, 2)],
              bs_old_km=[round(min(r["bs_old"] for r in rowsD) / 1e3, 2), round(max(r["bs_old"] for r in rowsD) / 1e3, 2)],
              new_in_centre_cell=sum(r["new_in_centre"] for r in rowsD), new_is_cell_cl=sum(r["new_is_cl"] for r in rowsD))
    return dict(site=site, A=A, B=B, C=C_, D=Dd)


def figures():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection, LineCollection
    from matplotlib.colors import ListedColormap, BoundaryNorm
    INK, INK2, SURF, LAKE, CELL = "#191919", "#666666", "#ffffff", "#e4e4e4", "#bdbdbd"
    CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
    SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
    DIV = ["#1757ac", "#6aabf1", "#cce3fd", "#eeeeee", "#fde0c8", "#f8a46f", "#d9581c"]
    ORANGE = "#f47230"
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})

    def save(fig, name, L):
        fig.savefig(f"{FIG}/{name}{'-labelled' if L else ''}.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)

    def greedy(owner):
        adj = collections.defaultdict(set)
        for h, c in owner.items():
            for d in NB:
                o = owner.get((h[0] + d[0], h[1] + d[1]))
                if o is not None and o != c:
                    adj[c].add(o)
        col = {}
        for c in sorted(set(owner.values())):
            col[c] = next(k for k in range(len(CAT)) if all(col.get(o) != k for o in adj[c]))
        return col

    def borders(owner):
        segs = []
        for h in owner:
            C = corners(h)
            for d in NB:
                n2 = (h[0] + d[0], h[1] + d[1])
                if n2 in owner and owner[n2] != owner[h] and h < n2:
                    sh = [p for p in C if any(math.dist(p, q) < 1e-3 for q in corners(n2))]
                    if len(sh) == 2:
                        segs.append(sh)
        return segs

    site, md, name = SITES[0]
    D = load(site)
    own, dev = D["own"], D["dev"]
    domain = set(own)
    xy = np.array([(d["x"], d["y"]) for d in dev])

    # n1: placement, a 700 m square with holes where draws were rejected most
    nodes, rej, exp, _, (PX, PY, aoi, hole, keys, half, step) = placement(md, domain)
    R_ = np.array(rej)
    t = cKDTree(R_)
    w = 350

    def hole_share(c):
        i0, i1 = int((c[1] - w + half) / step), int((c[1] + w + half) / step)
        j0, j1 = int((c[0] - w + half) / step), int((c[0] + w + half) / step)
        return float((hole & aoi)[max(0, i0):i1, max(0, j0):j1].mean())
    n_near = [len(v) for v in t.query_ball_point(R_, w)]
    c0 = R_[max(range(len(R_)), key=lambda i: (0.1 <= hole_share(R_[i]) <= 0.5, n_near[i]))]
    box = lambda P: (np.abs(P[:, 0] - c0[0]) <= w) & (np.abs(P[:, 1] - c0[1]) <= w)
    sl = (slice(max(0, int((c0[1] - w + half) / step)), int((c0[1] + w + half) / step) + 1),
          slice(max(0, int((c0[0] - w + half) / step)), int((c0[0] + w + half) / step) + 1))
    dk = np.isin(keys, [h[0] * 100000 + h[1] for h in domain]).reshape(PX.shape)
    hexes = {(int(q), int(r)) for q, r in zip(*cells_of(PX[sl].ravel(), PY[sl].ravel()))}
    per = collections.Counter(n[2] for n in nodes)
    for L in (False, True):
        fig, axs = plt.subplots(1, 3, figsize=(15, 5.2))
        img = np.full(PX[sl].shape + (3,), 1.0)
        land_rgb, hole_rgb, dom_rgb = np.array([0.85, 0.92, 0.86]), np.array([0.62, 0.76, 0.92]), np.array([0.62, 0.82, 0.66])
        a_, h_, d_ = aoi[sl], hole[sl], dk[sl]
        img[a_ & ~h_] = land_rgb
        img[a_ & ~h_ & d_] = dom_rgb
        img[a_ & h_] = hole_rgb
        ext = (PX[sl].min() - step / 2, PX[sl].max() + step / 2, PY[sl].min() - step / 2, PY[sl].max() + step / 2)
        for ax in axs[:2]:
            ax.imshow(img, origin="lower", extent=ext, interpolation="nearest")
            ax.add_collection(PolyCollection([corners(h) for h in hexes], facecolors="none", edgecolors=INK2, linewidths=0.5))
            ax.add_collection(PolyCollection([corners(h) for h in hexes if h in domain], facecolors="none", edgecolors=INK,
                                             linewidths=1.2))
        P = np.array([(x, y) for x, y, _, _ in nodes])
        b = box(P)
        axs[1].scatter(P[b, 0], P[b, 1], s=5, color=INK, linewidths=0)
        rb = box(R_)
        axs[1].scatter(R_[rb, 0], R_[rb, 1], s=22, marker="x", color="#d9581c", linewidths=1.0)
        hs = [h for h in hexes if h in domain]
        z = np.array([(per[h] - exp[h[0] * 100000 + h[1]]) / math.sqrt(exp[h[0] * 100000 + h[1]]) for h in hs])
        pc = PolyCollection([corners(h) for h in hs], array=z, cmap=ListedColormap(DIV),
                            norm=BoundaryNorm([-3.5, -2.5, -1.5, -0.5, 0.5, 1.5, 2.5, 3.5], len(DIV)), edgecolors=SURF, linewidths=0.6)
        axs[2].add_collection(pc)
        axs[2].add_collection(PolyCollection([corners(h) for h in hexes if h not in domain], facecolors=SURF, edgecolors=CELL,
                                             linewidths=0.6))
        for ax in axs:
            ax.set_xlim(c0[0] - w, c0[0] + w); ax.set_ylim(c0[1] - w, c0[1] + w); ax.set_aspect("equal")
            ax.set_xticks([]); ax.set_yticks([])
            for s_ in ax.spines.values():
                s_.set_color(CELL)
        if L:
            axs[0].set_title("Điểm ảnh 10 m: đất trong miền, đất ngoài miền, lỗ; cell", loc="left", fontsize=9)
            axs[1].set_title("Node rút được (chấm) và lượt bị loại (dấu x)", loc="left", fontsize=9)
            axs[2].set_title("Số node mỗi cell trừ kỳ vọng, chia căn kỳ vọng", loc="left", fontsize=9)
            fig.colorbar(pc, ax=axs[2], fraction=0.046, pad=0.02, ticks=[-3, -2, -1, 0, 1, 2, 3])
        save(fig, "n1-placement", L)

    # n2: clusters, first medoids, first growth, final
    owner, med, it, init, first, walled, moves = trace_partition(domain, CAP, random.Random(SEED))
    col = greedy(owner)   # one colour per cluster index in both panels: cluster i grows from medoid i throughout
    for L in (False, True):
        fig, axs = plt.subplots(1, 3, figsize=(15, 5.4))
        for ax, (own_, meds) in zip(axs, ((None, init), (first, init), (owner, med))):
            ax.add_collection(PolyCollection([corners(h) for h in D["lakes"]], facecolors=LAKE, edgecolors=SURF, linewidths=0.15))
            if own_ is None:
                ax.add_collection(PolyCollection([corners(h) for h in domain], facecolors="#cfe6d8", edgecolors=SURF, linewidths=0.15))
            else:
                hs = sorted(own_)
                ax.add_collection(PolyCollection([corners(h) for h in hs], facecolors=[CAT[col[own_[h]]] for h in hs],
                                                 edgecolors=SURF, linewidths=0.15, alpha=0.85))
                rest = [h for h in domain if h not in own_]
                ax.add_collection(PolyCollection([corners(h) for h in rest], facecolors="#9a9a9a", edgecolors=SURF, linewidths=0.15))
                ax.add_collection(LineCollection(borders(own_), colors=INK, linewidths=0.8))
            M = np.array([centre(m) for m in meds])
            ax.scatter(M[:, 0], M[:, 1], s=30, color=INK, edgecolors=SURF, linewidths=0.8, zorder=3)
            ax.autoscale(); ax.set_aspect("equal"); ax.axis("off")
        if L:
            axs[0].set_title("Bước 1: 13 medoid đầu (xa nhau nhất theo số chặng)", loc="left", fontsize=9)
            axs[1].set_title("Bước 2: lan đồng thời từ medoid, mỗi cụm tối đa 72 cell", loc="left", fontsize=9)
            axs[2].set_title(f"Sau {it} vòng: cụm cuối và medoid cuối", loc="left", fontsize=9)
        save(fig, "n2-clusters", L)

    # n3: CL of one cell (the cell of the CH of the cluster whose CH moved most) and CL distances to the centroid
    rows = {(int(r["q"]), int(r["r"])): r for r in D["cells"]}
    ch = D["mj"]["channel"]
    prr = lambda d: np.exp(-10 ** ((G.SENS - G.P_TX + ch["pl0"] + 10 * ch["n"] * np.log10(np.maximum(d, 1.0))) / 10))
    by = collections.defaultdict(list)
    for j, d in enumerate(dev):
        by[d["h"]].append(j)
    h0 = min(by, key=lambda h: (abs(len(by[h]) - 23), abs(float(rows[h]["etx_old"]) - 1.15), h))
    J = by[h0]
    P = xy[J]
    p = prr(np.linalg.norm(P[:, None] - P[None], axis=2))
    Cm = np.where(p >= 0.1, 1 / p, 0.0)
    np.fill_diagonal(Cm, 0.0)
    E = shortest_path(Cm, directed=False)
    tot = E.sum(axis=0) / (len(J) - 1)
    jn, jo = J.index(int(rows[h0]["cl_new"])), J.index(int(rows[h0]["cl_old"]))
    dn, do = [], []
    for h, JJ in by.items():
        g = xy[JJ].mean(axis=0)
        dn.append(np.linalg.norm(xy[int(rows[h]["cl_new"])] - g))
        do.append(np.linalg.norm(xy[int(rows[h]["cl_old"])] - g))
    for L in (False, True):
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.5, 5.2), gridspec_kw={"width_ratios": [1, 1.15]})
        a1.add_collection(PolyCollection([corners(h0)], facecolors="none", edgecolors=INK2, linewidths=1.0))
        a1.add_collection(LineCollection([(P[jn], P[i]) for i in range(len(J)) if i != jn], colors="#9a9a9a", linewidths=0.6))
        sc = a1.scatter(P[:, 0], P[:, 1], c=tot, cmap=ListedColormap(SEQ[::-1]), s=60, edgecolors=SURF, linewidths=0.6, zorder=3)
        a1.scatter(*P[jn], s=260, facecolors="none", edgecolors=INK, linewidths=2.0, zorder=4)
        a1.scatter(*P[jo], s=260, facecolors="none", edgecolors=ORANGE, linewidths=2.0, zorder=4)
        a1.set_aspect("equal"); a1.axis("off"); a1.autoscale()
        bins = np.arange(0, 105, 5)
        a2.hist(do, bins=bins, histtype="step", color=ORANGE, linewidth=2)
        a2.hist(dn, bins=bins, histtype="step", color=INK, linewidth=2)
        a2.spines[["top", "right"]].set_visible(False)
        if L:
            a1.set_title("Một cell: màu là ETX trung bình tới các node khác (đậm là nhỏ); vòng đen CL mới, vòng cam CL cũ",
                         loc="left", fontsize=9)
            a2.set_title("Mọi cell của Kẻ Gỗ: khoảng cách từ CL tới trọng tâm các node trong cell", loc="left", fontsize=9)
            a2.set_xlabel("m"); a2.set_ylabel("số cell")
            fig.colorbar(sc, ax=a1, fraction=0.046, pad=0.02)
        else:
            a2.set_xticklabels([]); a2.set_yticklabels([])
        save(fig, "n3-cl", L)

    # n4: CH, one cluster (the CH that moved most) and the whole map
    k0 = int(max(D["clus"], key=lambda r: float(r["moved_m"]))["cluster"])
    r0 = next(r for r in D["clus"] if int(r["cluster"]) == k0)
    cells = [h for h in domain if own[h] == k0]
    e = ecc_in(cells)
    segs = outer_edges(cells)
    far = [h for h in cells if seg_dist(centre(h), segs) >= D["margin"][k0]]
    i0 = next(i for i, m in enumerate(med) if owner[m] + 1 == k0)
    cen = min(cells, key=lambda h: (e[h][0], e[h][1]))
    bs = np.array(D["mj"]["bs"])
    for L in (False, True):
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 6.2), gridspec_kw={"width_ratios": [1, 1.25]})
        lo, hi = min(v[0] for v in e.values()), max(v[0] for v in e.values())
        pc = PolyCollection([corners(h) for h in cells], array=np.array([e[h][0] for h in cells]), cmap=ListedColormap(SEQ[::-1][:hi - lo + 1]),
                            norm=BoundaryNorm(np.arange(lo - 0.5, hi + 1), hi - lo + 1), edgecolors=SURF, linewidths=0.4)
        a1.add_collection(pc)
        nb = [h for h in D["lakes"] if any(math.dist(centre(h), centre(c)) < 400 for c in cells)]
        a1.add_collection(PolyCollection([corners(h) for h in nb], facecolors=LAKE, edgecolors=SURF, linewidths=0.4))
        a1.add_collection(LineCollection(segs, colors=INK, linewidths=1.2))
        a1.add_collection(PolyCollection([corners(h) for h in far], facecolors="none", edgecolors=SURF, linewidths=0.0, hatch="///"))
        a1.add_collection(PolyCollection([corners(cen)], facecolors="none", edgecolors=INK, linewidths=2.2))
        a1.scatter(*centre(med[i0]), s=30, color=SURF, edgecolors=INK, linewidths=1.0, zorder=4)
        a1.scatter(*xy[int(r0["ch_new"])], s=170, marker="*", color=INK, zorder=5)
        a1.scatter(*xy[int(r0["ch_old"])], s=80, marker="D", color=ORANGE, edgecolors=INK, linewidths=0.6, zorder=5)
        a1.autoscale(); a1.set_aspect("equal"); a1.axis("off")
        a2.add_collection(PolyCollection([corners(h) for h in D["lakes"]], facecolors=LAKE, edgecolors=SURF, linewidths=0.15))
        a2.add_collection(PolyCollection([corners(h) for h in domain], facecolors="#cfe6d8", edgecolors=SURF, linewidths=0.15))
        a2.add_collection(LineCollection(borders(own), colors=INK, linewidths=0.8))
        for r in D["clus"]:
            pn, po = xy[int(r["ch_new"])], xy[int(r["ch_old"])]
            a2.plot([po[0], pn[0]], [po[1], pn[1]], color=INK2, lw=1.0)
            a2.scatter(*po, s=40, marker="D", color=ORANGE, edgecolors=INK, linewidths=0.5, zorder=4)
            a2.scatter(*pn, s=110, marker="*", color=INK, zorder=5)
        a2.plot(*bs, "^", color=INK, ms=9)
        a2.autoscale(); a2.set_aspect("equal"); a2.axis("off")
        if L:
            a1.set_title(f"Cụm {k0}: màu là độ lệch tâm (chặng), gạch chéo là cell cách biên cụm từ {D['margin'][k0]} m",
                         loc="left", fontsize=9)
            a2.set_title("Cả bản đồ: sao đen CH mới (tâm cụm), thoi cam CH cũ (deploy-bin), tam giác trạm gốc", loc="left",
                         fontsize=9)
            fig.colorbar(pc, ax=a1, fraction=0.046, pad=0.02, ticks=range(lo, hi + 1))
        save(fig, "n4-ch", L)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    res = [check(s, md) for s, md, _ in SITES]
    json.dump(res, open(f"{OUT}/nodech.json", "w"), indent=1, ensure_ascii=False)
    for r in res:
        print(json.dumps(r, ensure_ascii=False))
    figures()
    print("figures ok")
