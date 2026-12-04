"""Mesh checks of node placements at several densities (chatlog 459-460): is the mesh intact, and how even is the spacing.

    python3 p0_place.py OUT.json WORK [WORK ...]

Each WORK is a folder of uav-l2/tools/forest_map.py (--place uniform or disc, --strong 0.05). Links are the reliable ones, the
distance R_L at which a frame gets through with probability 0.9 under Rayleigh fading at the map's mean path loss
(g2g_forest.link_range, 106 m on the forest channel). The mesh is intact when
  (i)   the nodes form one connected graph over those links, no node isolated;
  (ii)  every domain cell holds a node, and the nodes of a cell are connected through nodes of that cell only;
  (iii) the cells form one connected graph over the adjacent pairs that have a link between a node of each (a CGW link); a pair
        without one (water between, or a gap) is a hole in that graph like a lake. Such pairs are counted too.
Also: nearest-neighbour distance, nodes per cell, the share of strong nodes and of cells holding one (the CH candidates).
Writes OUT.json (one row per WORK) and prints it.
"""
import collections, csv, glob, json, os, sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [f"{HERE}/../../../uav-l2/tools"]
import g2g_forest as G  # noqa: E402

NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]


def load(W):
    mj = json.load(open(f"{W}/map.json"))
    land = {(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{W}/domain-cells.csv")) if r["type"] == "land"}
    rows = [r for f in sorted(glob.glob(f"{W}/c*-nodesin.csv")) for r in csv.DictReader(open(f))]
    xy = np.array([(float(r["x"]), float(r["y"])) for r in rows])
    cell = [(int(r["q"]), int(r["r"])) for r in rows]
    cap = np.array([float(r.get("cap", "nan")) for r in rows])
    return mj, land, xy, cell, cap


def check(W):
    mj, land, xy, cell, cap = load(W)
    ch = mj["channel"]
    rl = G.link_range(ch["pl0"], ch["n"])
    N = len(xy)
    tree = cKDTree(xy)
    P = np.array(sorted(tree.query_pairs(rl)))
    A = coo_matrix((np.ones(len(P)), (P[:, 0], P[:, 1])), shape=(N, N))
    ncomp, lab = connected_components(A, directed=False)
    deg = np.bincount(P.ravel(), minlength=N)
    # (ii) per cell
    by = collections.defaultdict(list)
    for j, h in enumerate(cell):
        by[h].append(j)
    same = np.array([cell[a] == cell[b] for a, b in P])
    Ps = P[same]
    As = coo_matrix((np.ones(len(Ps)), (Ps[:, 0], Ps[:, 1])), shape=(N, N))
    _, labs = connected_components(As, directed=False)
    split = sum(len({labs[j] for j in J}) > 1 for J in by.values())
    empty = len(land - set(by))
    # (iii) adjacent cell pairs with a link
    linked = {tuple(sorted((cell[a], cell[b]))) for a, b in P[~same]}
    adj = {tuple(sorted((h, (h[0] + d[0], h[1] + d[1])))) for h in land for d in NB if (h[0] + d[0], h[1] + d[1]) in land}
    nolink = len(adj - linked)
    idx = {h: i for i, h in enumerate(sorted(land))}
    E = np.array([(idx[a], idx[b]) for a, b in adj & linked]).reshape(-1, 2)
    cgc = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(len(idx), len(idx))), directed=False)[0]
    nn = tree.query(xy, k=2)[0][:, 1]
    cnt = np.array([len(by.get(h, [])) for h in land])
    strong = cap > 0.5
    cand = {cell[j] for j in np.flatnonzero(strong)}
    big = np.bincount(lab).max()
    return dict(work=os.path.basename(W.rstrip("/")), place=mj.get("place", "uniform"), spacing=mj.get("spacing"), R=mj["R"],
                R_L=round(rl, 1), nodes=N, cells=len(land), components=int(ncomp), largest_share=round(big / N, 5),
                isolated=int((deg == 0).sum()), empty_cells=empty, split_cells=split, adjacent_pairs=len(adj),
                pairs_without_link=nolink, cell_graph_components=int(cgc), relays=mj.get("relays", 0), dropped=mj.get("dropped", 0),
                intact=bool(ncomp == 1 and empty == 0 and split == 0 and cgc == 1),
                nn_m=dict(min=round(float(nn.min()), 1), p5=round(float(np.percentile(nn, 5)), 1),
                          median=round(float(np.median(nn)), 1), p95=round(float(np.percentile(nn, 95)), 1)),
                degree=dict(min=int(deg.min()), median=float(np.median(deg))),
                per_cell=dict(min=int(cnt.min()), median=float(np.median(cnt)), max=int(cnt.max()),
                              cv=round(float(cnt.std() / cnt.mean()), 3)),
                strong_share=round(float(strong.mean()), 4), candidate_cells=len(cand),
                candidate_cell_share=round(len(cand) / len(land), 3), clusters=mj["clusters"])


if __name__ == "__main__":
    out = [check(W) for W in sys.argv[2:]]
    json.dump(out, open(sys.argv[1], "w"), indent=1)
    for r in out:
        print(json.dumps(r))
