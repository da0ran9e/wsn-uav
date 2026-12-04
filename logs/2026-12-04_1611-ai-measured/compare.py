"""Chatlog 464: p0_ai.py before (ai463: every adjacent pair linked, HE/HT) and with --cells (ai464: CGW pairs that exist, ETX of
each cell), at H = 5; cover on the CGW graph; clusters split on the CGW graph. Usage: python3 compare.py FOREST_DIR"""
import collections, csv, sys
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components, shortest_path
F = sys.argv[1]
print("map            | AI glob old/new  busy%rho5 old/new  far new  into new  AI∩CH | AI clus old/new  busy%rho5 old/new | uncovered old/new | clusters split on CGW graph (pieces)")
for rho in (816, 400, 200, 100):
    for site in ("kego", "algonquin", "bausau"):
        m = f"pl-{site}-{rho}-disc"
        rows = {}
        for tag in ("ai463", "ai464"):
            for r in csv.DictReader(open(f"{F}/{tag}/p0ai-{m}.csv")):
                if r["H"] == "5":
                    rows[(tag, r["variant"])] = r
        own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{F}/{m}/clusters.csv"))}
        cells = sorted(own)
        idx = {h: i for i, h in enumerate(cells)}
        e = [(idx[(int(r["qA"]), int(r["rA"]))], idx[(int(r["qB"]), int(r["rB"]))]) for r in csv.DictReader(open(f"{F}/cells-priorauto/{m}-cgw.csv"))]
        N = len(cells)
        A = csr_matrix((np.ones(2 * len(e)), ([a for a, b in e] + [b for a, b in e], [b for a, b in e] + [a for a, b in e])), shape=(N, N))
        D = shortest_path(A, unweighted=True, directed=False)
        unc = []
        for tag in ("ai463", "ai464"):
            S = [idx[(int(r["q"]), int(r["r"]))] for r in csv.DictReader(open(f"{F}/{tag}/ai-{m}-global-H5.csv"))]
            unc.append(int((D[S].min(axis=0) > 5).sum()))
        split = []
        for k in sorted(set(own.values())):
            mem = [idx[h] for h in cells if own[h] == k]
            sub = A[mem][:, mem]
            n = connected_components(sub, directed=False)[0]
            if n > 1:
                split.append(f"{k}:{n}")
        g0, g1, c0, c1 = rows[("ai463", "global")], rows[("ai464", "global")], rows[("ai463", "cluster")], rows[("ai464", "cluster")]
        pc = lambda r: f"{100 * float(r['busy_rho5']):.1f}"
        print(f"{site[:4]}-{rho:<4d}      | {g0['ai']:>3s} / {g1['ai']:>3s}        {pc(g0):>4s} / {pc(g1):>4s}       {g1['far']:>3s}   {g1['devices_into_busiest']:>5s}   {g1['ai_on_ch']:>2s}  "
              f"| {c0['ai']:>3s} / {c1['ai']:>3s}        {pc(c0):>4s} / {pc(c1):>4s}       | {unc[0]:3d} / {unc[1]:3d}   | {' '.join(split) or '-'}")
