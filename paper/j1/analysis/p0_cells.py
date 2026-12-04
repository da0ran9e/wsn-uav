"""Distributed cell formation of phase 0 (chatlog 459-460): every node finds its cell from its coordinates, then the nodes of a
cell build the cell (CL, the CGW toward each adjacent cell, routing tables) with one algorithm that every node runs.

    python3 p0_cells.py WORK OUT_DIR [--hello 8] [--usable 0.25] [--near 0.1] [--seed 1] [--params energy_params.yaml]

WORK: a folder of uav-l2/tools/forest_map.py --strong (nodes with their capability). The channel is the map's: mean path loss,
the static shadowing of each node pair (the draws of the ns-3 channel for --seed) and Rayleigh fading per frame
(p0_tsch.link_prr). Steps, the same in every node:
  1 cell: from its coordinates and the lattice every node knows (R, orientation, origin) the node computes its cell (q, r);
  2 hello: every node broadcasts --hello beacons; a beacon carries how many beacons the sender has heard from each neighbour,
    so both ends of a link learn both counts; the quality of a link is the smaller of its two delivery ratios, usable from
    --usable, its cost ETX = 1 / quality. Links are tried between nodes of one cell, and between nodes of adjacent cells up to
    twice the reliable range;
  3 link state: inside its cell every node floods an advertisement of its capability, its usable links inside the cell and
    its best link toward each adjacent cell; every node of the cell rebroadcasts each advertisement once, so every node ends
    with the same view of its cell (flooding taken as reliable);
  4 CL: on that view, least-ETX paths inside the cell; the CL is the node of highest capability among those whose mean ETX to
    the other nodes is within (1 + --near) of the least mean (chatlog 460); ties to the lower id;
  5 CGW: toward each adjacent cell, the usable link of best quality between a node of each cell, ties (with a few beacons most
    short links score 1) to the shorter link (the nodes know their coordinates), then the higher sum of capabilities, then the
    lower ids; both cells hold the same links, qualities and positions, so both choose the same pair;
  6 routing table: every node's next hop, hop count and ETX toward the CL and toward each CGW of its cell (one row per CGW and
    the adjacent cell it serves), on least-ETX paths inside the cell.
Also checks the CHs that forest_map.py chose at the base station (ch.csv): strong, in the medoid cell of their cluster, the
cluster sizes, connected clusters. Writes OUT_DIR/<map>-cells.csv (per cell), <map>-cgw.csv (per adjacent cell pair),
<map>-routes.csv (the routing tables: node, q, r, role CL or CGW, dest, toward_q, toward_r (the cell the CGW leads to; the node's
own cell for the CL), next (-1 at the destination), hops, etx), <map>-cells.json (summary: frames by step, checks).
"""
import argparse, collections, csv, glob, json, math, os, sys

import numpy as np
from scipy.sparse.csgraph import shortest_path
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, f"{HERE}/../../../uav-l2/tools"]
import g2g_forest as G  # noqa: E402
from p0_tsch import link_prr, load_params  # noqa: E402

NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
PAYLOAD = 100   # bytes of an 802.15.4 frame left for an advertisement


def cell_of(x, y, R):
    """The pointy-top axial cell of a point (map_gen.cell_at with the radius R)."""
    q, r = (math.sqrt(3) / 3 * x - y / 3) / R, (2 / 3 * y) / R
    s = -q - r
    rq, rr, rs = round(q), round(r), round(s)
    dq, dr, ds = abs(rq - q), abs(rr - r), abs(rs - s)
    if dq > dr and dq > ds:
        rq = -rr - rs
    elif dr > ds:
        rr = -rq - rs
    return rq, rr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work"); ap.add_argument("out")
    ap.add_argument("--hello", type=int, default=8)
    ap.add_argument("--usable", type=float, default=0.25)
    ap.add_argument("--near", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--params", default=f"{HERE}/energy_params.yaml")
    A = ap.parse_args()
    W, name = A.work.rstrip("/"), os.path.basename(A.work.rstrip("/"))
    os.makedirs(A.out, exist_ok=True)
    mj = json.load(open(f"{W}/map.json"))
    ch, R = mj["channel"], mj["R"]
    own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
    rows = [r for k in sorted(set(own.values())) for r in csv.DictReader(open(f"{W}/c{k}-nodesin.csv"))]
    xy = np.array([(float(r["x"]), float(r["y"])) for r in rows])
    cap = np.array([float(r["cap"]) for r in rows])
    N = len(xy)

    # 1 every node computes its cell
    cell = [cell_of(x, y, R) for x, y in xy]
    assert all(c == (int(r["q"]), int(r["r"])) for c, r in zip(cell, rows)), "a node computes a cell other than the map's"
    by = collections.defaultdict(list)
    for j, h in enumerate(cell):
        by[h].append(j)

    # 2 hello: pairs in one cell, and pairs of adjacent cells up to twice the reliable range
    rl = G.link_range(ch["pl0"], ch["n"])
    P = np.array(sorted(cKDTree(xy).query_pairs(2 * max(R, rl))))
    ca, cb = np.array([cell[a] for a in P[:, 0]]), np.array([cell[b] for b in P[:, 1]])
    same = (ca == cb).all(axis=1)
    dcell = cb - ca
    adj = np.array([tuple(d) in NB for d in dcell.tolist()]) & ~same
    d = np.linalg.norm(xy[P[:, 0]] - xy[P[:, 1]], axis=1)
    keep = same | (adj & (d <= 2 * rl))
    P, same, d = P[keep], same[keep], d[keep]
    prr = link_prr(xy, ch, load_params(A.params), A.seed, True)(P[:, 0], P[:, 1])
    rng = np.random.default_rng(A.seed)
    heard = np.minimum(rng.binomial(A.hello, prr), rng.binomial(A.hello, prr))   # each end hears the other's beacons
    qual = heard / A.hello
    use = qual >= A.usable

    # 3 link state: advertisement of each node = capability, usable links in the cell, best link toward each adjacent cell
    inner = collections.defaultdict(int)
    best_out = collections.defaultdict(dict)
    for (a, b), s_, u, q in zip(P, same, use, qual):
        if not u:
            continue
        if s_:
            inner[a] += 1
            inner[b] += 1
        else:
            for x, y in ((a, b), (b, a)):
                best_out[x][cell[y]] = max(best_out[x].get(cell[y], 0.0), q)
    adv_bytes = np.array([8 + 3 * (inner[j] + len(best_out[j])) for j in range(N)])
    adv_frames = np.ceil(adv_bytes / PAYLOAD).astype(int)
    lsa_tx = sum(len(J) * int(adv_frames[J].sum()) for J in by.values())   # every node of the cell sends each advertisement once

    # 4 CL and 6 routing tables, cell by cell, on the cell's view
    link = collections.defaultdict(list)
    for (a, b), s_, u, q in zip(P, same, use, qual):
        if s_ and u:
            link[cell[a]].append((a, b, 1 / q))
    crow, views, CL, split = [], {}, {}, 0
    for h, J in sorted(by.items()):
        idx = {j: i for i, j in enumerate(J)}
        M = np.zeros((len(J), len(J)))
        for a, b, w in link[h]:
            M[idx[a], idx[b]] = M[idx[b], idx[a]] = w
        E, pred = shortest_path(M, directed=False, return_predecessors=True)
        reach = np.isfinite(E).sum(axis=1)
        mean = np.where(reach > 1, np.where(np.isfinite(E), E, 0).sum(axis=1) / np.maximum(reach - 1, 1), np.inf)
        full = reach == len(J)
        pool = np.flatnonzero(full) if full.any() else np.arange(len(J))
        lo = mean[pool].min()
        near = [i for i in pool if mean[i] <= (1 + A.near) * lo]
        c = max(near, key=lambda i: (cap[J[i]], -J[i]))
        CL[h] = J[c]
        views[h] = (J, idx, E, pred)
        split += int(not full.all())
        g = xy[J].mean(axis=0)
        crow.append(dict(q=h[0], r=h[1], cluster=own[h], nodes=len(J), strong=int((cap[J] > 0.5).sum()), cl=J[c],
                         cl_strong=int(cap[J[c]] > 0.5), cl_mean_etx=round(float(mean[c]), 4), best_mean_etx=round(float(lo), 4),
                         cl_to_centroid_m=round(float(np.linalg.norm(xy[J[c]] - g)), 1), connected=int(full.all())))

    # 5 CGW toward each adjacent cell
    cand = collections.defaultdict(list)
    for (a, b), s_, u, q, dd in zip(P, same, use, qual, d):
        if not s_ and u:
            h1, h2 = sorted((cell[a], cell[b]))
            x, y = (a, b) if cell[a] == h1 else (b, a)
            cand[(h1, h2)].append((-q, dd, -(cap[x] + cap[y]), min(x, y), max(x, y), x, y, q, dd))
    land = set(by)
    pairs = {tuple(sorted((h, (h[0] + e[0], h[1] + e[1])))) for h in land for e in NB if (h[0] + e[0], h[1] + e[1]) in land}
    grow = []
    for hp in sorted(pairs):
        if hp in cand:
            best = min(cand[hp])
            grow.append(dict(qA=hp[0][0], rA=hp[0][1], qB=hp[1][0], rB=hp[1][1], gwA=best[5], gwB=best[6],
                             quality=round(best[7], 3), metres=round(float(best[8]), 1), inter=int(own[hp[0]] != own[hp[1]])))
    cgw_nodes = collections.defaultdict(set)   # (CGW node, the adjacent cell it leads to)
    for g_ in grow:
        cgw_nodes[(g_["qA"], g_["rA"])].add((g_["gwA"], (g_["qB"], g_["rB"])))
        cgw_nodes[(g_["qB"], g_["rB"])].add((g_["gwB"], (g_["qA"], g_["rA"])))

    # 6 routing tables: toward the CL and toward each CGW, from the least-ETX paths of step 4
    trow = []
    for h, (J, idx, E, pred) in sorted(views.items()):
        for dst, role, tw in [(CL[h], "CL", h)] + [(g_, "CGW", t) for g_, t in sorted(cgw_nodes[h])]:
            c = idx[dst]
            for i, j in enumerate(J):
                hop, k = 0, i
                while k != c and pred[c, k] >= 0:
                    k = pred[c, k]
                    hop += 1
                ok = k == c
                trow.append((j, h, role, dst, tw, J[pred[c, i]] if i != c and ok else -1, hop if ok else -1,
                             float(E[i, c]) if ok else float("inf")))

    # the CHs of the base station (forest_map.py ch.csv)
    chs = list(csv.DictReader(open(f"{W}/ch.csv")))
    sizes = collections.Counter(own.values())
    ch_rows = []
    for r in chs:
        k, hq = int(r["cluster"]), (int(r["q"]), int(r["r"]))
        j = next(j for j in by[hq] if abs(xy[j][0] - float(r["x"])) < 1e-3 and abs(xy[j][1] - float(r["y"])) < 1e-3)
        ch_rows.append(dict(cluster=k, node=j, strong=bool(cap[j] > 0.5), in_cluster=own[hq] == k, is_cl=CL[hq] == j,
                            strongest_of_cell=bool(cap[j] >= cap[[i for i in by[hq] if cap[i] > 0.5]].max()),
                            bs_km=round(float(np.linalg.norm(xy[j] - np.array(mj["bs"]))) / 1e3, 2)))

    def connected(cells):
        s0 = next(iter(cells)); seen, st = {s0}, [s0]
        while st:
            h = st.pop()
            for e in NB:
                n2 = (h[0] + e[0], h[1] + e[1])
                if n2 in cells and n2 not in seen:
                    seen.add(n2); st.append(n2)
        return len(seen) == len(cells)

    with open(f"{A.out}/{name}-cells.csv", "w") as f:
        w = csv.DictWriter(f, fieldnames=list(crow[0])); w.writeheader(); w.writerows(crow)
    with open(f"{A.out}/{name}-cgw.csv", "w") as f:
        w = csv.DictWriter(f, fieldnames=list(grow[0])); w.writeheader(); w.writerows(grow)
    with open(f"{A.out}/{name}-routes.csv", "w") as f:
        f.write("node,q,r,role,dest,toward_q,toward_r,next,hops,etx\n")
        for j, h, role, dst, tw, nxt, hop, etx in trow:
            f.write(f"{j},{h[0]},{h[1]},{role},{dst},{tw[0]},{tw[1]},{nxt},{hop},{etx:.4f}\n")
    hops = np.array([t[6] for t in trow if t[2] == "CL"])
    hg = np.array([t[6] for t in trow if t[2] == "CGW"])
    cd = np.array([r["cl_to_centroid_m"] for r in crow])
    summ = dict(map=name, R=R, nodes=N, cells=len(by), hello=A.hello, usable=A.usable, near=A.near,
                cells_match_coordinates=True, split_cells=split,
                links=dict(tried=len(P), usable=int(use.sum()), inner_usable=int((use & same).sum())),
                cl=dict(strong_share=round(float(np.mean([r["cl_strong"] for r in crow])), 3),
                        to_centroid_m=dict(median=round(float(np.median(cd)), 1), p90=round(float(np.percentile(cd, 90)), 1)),
                        mean_etx_ratio_max=round(max(r["cl_mean_etx"] / r["best_mean_etx"] for r in crow), 4),
                        cells_with_strong=int(sum(r["strong"] > 0 for r in crow))),
                hops_to_cl=dict(max=int(hops.max()), share_direct=round(float((hops == 1).sum() / max(1, (hops >= 1).sum())), 4),
                                unreached=int((hops < 0).sum())),
                hops_to_cgw=dict(max=int(hg.max()), share_direct=round(float((hg == 1).sum() / max(1, (hg >= 1).sum())), 4),
                                 unreached=int((hg < 0).sum())),
                cgw=dict(adjacent_pairs=len(pairs), with_cgw=len(grow), quality_median=round(float(np.median([g_["quality"] for g_ in grow])), 3),
                         quality_p10=round(float(np.percentile([g_["quality"] for g_ in grow], 10)), 3),
                         metres_median=round(float(np.median([g_["metres"] for g_ in grow])), 1),
                         per_cell_max=max(len(v) for v in cgw_nodes.values())),
                frames=dict(hello=N * A.hello, link_state=int(lsa_tx), per_node=round((N * A.hello + lsa_tx) / N, 1),
                            advert_bytes_median=float(np.median(adv_bytes)), table_entries=len(trow)),
                ch=dict(clusters=len(chs), sizes=[min(sizes.values()), max(sizes.values())],
                        connected=all(connected({h for h in own if own[h] == k}) for k in sizes),
                        all_strong=all(r["strong"] for r in ch_rows), all_in_cluster=all(r["in_cluster"] for r in ch_rows),
                        strongest_of_cell=all(r["strongest_of_cell"] for r in ch_rows), also_cl=sum(r["is_cl"] for r in ch_rows),
                        bs_km=[min(r["bs_km"] for r in ch_rows), max(r["bs_km"] for r in ch_rows)]))
    json.dump(summ, open(f"{A.out}/{name}-cells.json", "w"), indent=1)
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
