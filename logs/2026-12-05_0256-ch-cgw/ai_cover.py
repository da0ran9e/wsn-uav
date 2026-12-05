"""Chatlog 465: AI cells of p0_ai.py --cells on the clusters chosen on the CGW graph: every cell within H hops of an AI cell on
the graph of CGW pairs (whole domain), and of an AI cell of its own cluster inside that cluster (per cluster). Usage:
python3 ai_cover.py FOREST_DIR"""
import collections, csv, sys
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import shortest_path
F = sys.argv[1]
print("map          H  global: AI uncovered | cluster: AI uncovered")
for rho in (816, 400, 200, 100):
    for site in ("kego", "algonquin", "bausau"):
        m = f"pl-{site}-{rho}-disc"
        clu = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{F}/cells-465/{m}-clusters.csv"))}
        cells = sorted(clu); idx = {h: i for i, h in enumerate(cells)}; N = len(cells)
        e = [(idx[(int(r["qA"]), int(r["rA"]))], idx[(int(r["qB"]), int(r["rB"]))]) for r in csv.DictReader(open(f"{F}/cells-465/{m}-cgw.csv"))]
        def graph(keep):
            ee = [(a, b) for a, b in e if keep[a] and keep[b]]
            A = csr_matrix((np.ones(2 * len(ee)), ([a for a, b in ee] + [b for a, b in ee], [b for a, b in ee] + [a for a, b in ee])), shape=(N, N))
            return shortest_path(A, unweighted=True, directed=False)
        Dg = graph(np.ones(N, bool))
        for H in (3, 5, 8):
            g = [idx[(int(r["q"]), int(r["r"]))] for r in csv.DictReader(open(f"{F}/ai-465/ai-{m}-global-H{H}.csv"))]
            unc_g = int((Dg[g].min(axis=0) > H).sum())
            c = [idx[(int(r["q"]), int(r["r"]))] for r in csv.DictReader(open(f"{F}/ai-465/ai-{m}-cluster-H{H}.csv"))]
            unc_c = 0
            for k in set(clu.values()):
                keep = np.array([clu[h] == k for h in cells])
                Dk = graph(keep)
                mine = [i for i in c if keep[i]]
                unc_c += int((Dk[np.ix_(mine, np.flatnonzero(keep))].min(axis=0) > H).sum()) if mine else int(keep.sum())
            print(f"{site[:4]}-{rho:<4d}  {H:2d}  {len(g):3d} {unc_g:4d}       | {len(c):3d} {unc_c:4d}")
