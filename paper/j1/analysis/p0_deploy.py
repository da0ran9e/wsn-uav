"""Phase-0 organisation of a forest map without the flight (chatlog 450): CL of every cell, CH of every cluster and one
gateway pair for every two adjacent cells, compared with the roles deploy-bin gives.

    python3 p0_deploy.py WORK OUT_DIR

WORK: a folder of `mission.py --forest ... --phase0` (map.json with the channel, clusters.csv, c<k>-nodesin.csv, and
deploy-bin's c<k>-nodes-s35.csv, c<k>-gateways-s35.csv). Links are planned on the mean path loss of the map's channel
(the BS does not know the shadowing; with --probe it would use the estimates instead): delivery
p(d) = exp(-10^((S - P_tx + PL(d)) / 10)) under Rayleigh fading, P_tx +10 dBm, S -100 dBm (g2g_forest.py), a link is
usable when p >= 0.1, its cost is ETX = 1 / p, and inside a cell the cost between two devices is the least-ETX path.
  CL     the device of the cell with the least total ETX from the other devices of the cell (gathering cost);
         deploy-bin takes the device with the highest obs x cpu x comm.
  CH     the CL of the cluster's centre cell: the least eccentricity in cell hops inside the cluster, then the least
         total hops; deploy-bin takes the strongest device at least 300 m from the cluster's edge, a margin that leaves
         room for the flight line through the CH.
  pairs  every two adjacent land cells, across cluster borders too (STATEMENT III.1.3): the two devices with the best
         planned link; deploy-bin builds them inside each cluster only.
Writes OUT_DIR/<map>-cells.csv (per cell: both CLs and their gathering cost), <map>-clusters.csv (per cluster: both CHs
with eccentricity and distance to the edge), <map>-pairs.csv (the gateway pairs) and <map>-deploy.json (summary).
"""
import collections, csv, glob, json, math, os, sys

import numpy as np
from scipy.sparse.csgraph import shortest_path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [f"{HERE}/../../../uav-l2/tools"]
import g2g_forest as G  # noqa: E402

NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]


def main():
    W, out = sys.argv[1].rstrip("/"), sys.argv[2]
    name = os.path.basename(W)
    os.makedirs(out, exist_ok=True)
    ch = json.load(open(f"{W}/map.json"))["channel"]
    prr = lambda d: np.exp(-10 ** ((G.SENS - G.P_TX + ch["pl0"] + 10 * ch["n"] * np.log10(np.maximum(d, 1.0))) / 10))
    cl = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
    dev = []   # (cluster, row in its files, x, y, q, r, score, edge distance, old CL, old CH)
    for k in sorted({*cl.values()}):
        for i, (a, b) in enumerate(zip(csv.DictReader(open(f"{W}/c{k}-nodesin.csv")),
                                       csv.DictReader(open(f"{W}/c{k}-nodes-s35.csv")))):
            assert (a["x"], a["q"], a["r"]) == (b["x"], b["q"], b["r"]) or float(a["x"]) == float(b["x"])
            dev.append((k, i, float(a["x"]), float(a["y"]), int(a["q"]), int(a["r"]), float(b["score"]), float(b["edgeM"]),
                        b["isCL"] == "1", b["isCH"] == "1"))
    xy = np.array([(d[2], d[3]) for d in dev])
    by = collections.defaultdict(list)
    for j, d in enumerate(dev):
        by[(d[4], d[5])].append(j)

    # CL of every cell: least total ETX, ties by score
    rows, new_cl = [], {}
    for h, J in sorted(by.items()):
        P = xy[J]
        p = prr(np.linalg.norm(P[:, None] - P[None], axis=2))
        C = np.where(p >= 0.1, 1 / p, 0.0)
        np.fill_diagonal(C, 0.0)
        E = shortest_path(C, directed=False)   # zero entries are no link
        reach = np.isfinite(E).sum(axis=0)
        tot = np.where(np.isfinite(E), E, 0).sum(axis=0)
        best = min(range(len(J)), key=lambda i: (-reach[i], tot[i], -dev[J[i]][6]))
        old = next(i for i in range(len(J)) if dev[J[i]][8])
        n = len(J) - 1 if len(J) > 1 else 1
        new_cl[h] = J[best]
        rows.append(dict(q=h[0], r=h[1], cluster=cl[h], devices=len(J), cl_old=J[old], cl_new=J[best],
                         etx_old=tot[old] / n, etx_new=tot[best] / n, etx_old_max=float(np.nanmax(np.where(np.isfinite(E[:, old]), E[:, old], np.nan))),
                         etx_new_max=float(np.nanmax(np.where(np.isfinite(E[:, best]), E[:, best], np.nan))),
                         unreached_old=len(J) - int(reach[old]), unreached_new=len(J) - int(reach[best])))
    with open(f"{out}/{name}-cells.csv", "w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

    # gateway pairs for every two adjacent cells
    pairs = []
    for h, J in by.items():
        for d in NB[:3]:
            g = (h[0] + d[0], h[1] + d[1])
            if g not in by:
                continue
            K = by[g]
            D = np.linalg.norm(xy[J][:, None] - xy[K][None], axis=2)
            i, j = np.unravel_index(np.argmin(D), D.shape)
            pairs.append(dict(qA=h[0], rA=h[1], qB=g[0], rB=g[1], gwA=J[i], gwB=K[j], metres=round(float(D[i, j]), 2),
                              prr=round(float(prr(D[i, j])), 4), inter=int(cl[h] != cl[g])))
    with open(f"{out}/{name}-pairs.csv", "w") as f:
        w = csv.DictWriter(f, fieldnames=list(pairs[0])); w.writeheader(); w.writerows(pairs)

    # CH of every cluster: centre cell of the cluster's cell graph
    crow = []
    for k in sorted({*cl.values()}):
        cells = [h for h in by if cl[h] == k]
        idx = {h: i for i, h in enumerate(cells)}
        A = np.zeros((len(cells), len(cells)))
        for h in cells:
            for d in NB:
                g = (h[0] + d[0], h[1] + d[1])
                if g in idx:
                    A[idx[h], idx[g]] = 1
        Dh = shortest_path(A, unweighted=True, directed=False)
        ecc, tot = Dh.max(axis=1), Dh.sum(axis=1)
        c = min(range(len(cells)), key=lambda i: (ecc[i], tot[i]))
        old = next(j for j, d in enumerate(dev) if d[0] == k and d[9])
        o = idx[(dev[old][4], dev[old][5])]
        newj = new_cl[cells[c]]
        crow.append(dict(cluster=k, cells=len(cells), ch_old=old, ecc_old=int(ecc[o]), hops_old=round(tot[o] / len(cells), 2),
                         edge_old=round(dev[old][7], 1), ch_new=newj, ecc_new=int(ecc[c]), hops_new=round(tot[c] / len(cells), 2),
                         edge_new=round(dev[newj][7], 1), moved_m=round(float(np.linalg.norm(xy[old] - xy[newj])), 1)))
    with open(f"{out}/{name}-clusters.csv", "w") as f:
        w = csv.DictWriter(f, fieldnames=list(crow[0])); w.writeheader(); w.writerows(crow)

    eo, en = np.array([r["etx_old"] for r in rows]), np.array([r["etx_new"] for r in rows])
    summ = dict(map=name, cells=len(rows), devices=len(dev), cl_changed=int(sum(r["cl_old"] != r["cl_new"] for r in rows)),
                etx_old_mean=float(eo.mean()), etx_new_mean=float(en.mean()), etx_old_p90=float(np.percentile(eo, 90)),
                etx_new_p90=float(np.percentile(en, 90)), unreached_old=int(sum(r["unreached_old"] for r in rows)),
                unreached_new=int(sum(r["unreached_new"] for r in rows)), pairs=len(pairs),
                pairs_inter=int(sum(p["inter"] for p in pairs)), pairs_weak=int(sum(p["prr"] < 0.9 for p in pairs)),
                ecc_old=[r["ecc_old"] for r in crow], ecc_new=[r["ecc_new"] for r in crow],
                ch_moved_m_median=float(np.median([r["moved_m"] for r in crow])))
    json.dump(summ, open(f"{out}/{name}-deploy.json", "w"), indent=1)
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
