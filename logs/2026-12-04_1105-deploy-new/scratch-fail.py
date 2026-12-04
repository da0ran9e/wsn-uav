"""Scratch: where the mesh checks fail for the near-even placements; land share of the cells involved, gap sizes."""
import collections, csv, glob, json, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
sys.path[:0] = ["/home/user/wsn-uav/uav-l2/tools", "/home/user/wsn-uav/paper/j1/analysis"]
import p0_place as PP, g2g_forest as G
NB = PP.NB
for W in sys.argv[1:]:
    mj, land, xy, cell, cap = PP.load(W)
    rl = G.link_range(mj["channel"]["pl0"], mj["channel"]["n"])
    tree = cKDTree(xy); P = np.array(sorted(tree.query_pairs(rl))); N = len(xy)
    by = collections.defaultdict(list)
    for j, h in enumerate(cell): by[h].append(j)
    same = np.array([cell[a] == cell[b] for a, b in P])
    As = coo_matrix((np.ones(same.sum()), (P[same, 0], P[same, 1])), shape=(N, N))
    _, labs = connected_components(As, directed=False)
    A = coo_matrix((np.ones(len(P)), (P[:, 0], P[:, 1])), shape=(N, N)); nc, lab = connected_components(A, directed=False)
    big = np.argmax(np.bincount(lab))
    out = [j for j in range(N) if lab[j] != big]
    print(W.split('/')[-1], "R", mj["R"], "nodes outside the main component:", len(out), [(round(xy[j][0]), round(xy[j][1]), cell[j]) for j in out][:6])
    for h, J in by.items():
        parts = collections.Counter(labs[j] for j in J)
        if len(parts) > 1:
            # gap between the pieces: least distance between nodes of different pieces
            Q = np.array(J); L = np.array([labs[j] for j in J])
            gaps = [np.min(np.linalg.norm(xy[Q[L == a]][:, None] - xy[Q[L != a]][None], axis=2)) for a in parts]
            print("  split cell", h, "pieces", sorted(parts.values(), reverse=True), "least gap %.0f m" % min(gaps))
    linked = {tuple(sorted((cell[a], cell[b]))) for a, b in P[~same]}
    adj = {tuple(sorted((h, (h[0] + d[0], h[1] + d[1])))) for h in land for d in NB if (h[0] + d[0], h[1] + d[1]) in land}
    miss = sorted(adj - linked)
    for a, b in miss[:8]:
        if a in by and b in by:
            D = np.linalg.norm(xy[by[a]][:, None] - xy[by[b]][None], axis=2)
            print("  no link", a, b, "closest pair %.0f m" % D.min(), "nodes", len(by[a]), len(by[b]))
    # the cell graph over linked adjacencies: connected?
    idx = {h: i for i, h in enumerate(sorted(land))}
    E = np.array([(idx[a], idx[b]) for a, b in linked if a in idx and b in idx])
    C = coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(len(idx), len(idx)))
    print("  cell graph over linked adjacencies: components", connected_components(C, directed=False)[0], "missing", len(miss))
