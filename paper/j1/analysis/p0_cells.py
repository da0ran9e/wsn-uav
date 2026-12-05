"""Distributed cell formation of phase 0 (chatlog 459-460, improved in 463): every node finds its cell from its coordinates, then
the nodes of a cell build the cell (CL, the CGW toward each adjacent cell, routing tables) with one algorithm that every node runs.

    python3 p0_cells.py WORK OUT_DIR [--hello 8] [--usable 0.25] [--near 0.1] [--prior auto|W] [--flood cover|all] [--seed 1]
                                     [--params energy_params.yaml]

WORK: a folder of uav-l2/tools/forest_map.py --strong (nodes with their capability). The channel is the map's: mean path loss,
the static shadowing of each node pair (the draws of the ns-3 channel for --seed) and Rayleigh fading per frame
(p0_tsch.link_prr). Steps, the same in every node:
  1 cell: from its coordinates and the lattice every node knows (R, orientation, origin) the node computes its cell (q, r);
  2 hello: every node broadcasts --hello short beacons, then one neighbour report: the neighbours of its own and the adjacent
    cells it heard at least --usable x --hello times, with the counts. Both ends of a link then know both counts; a link is
    usable when the smaller count reaches --usable x --hello. Its quality mixes that count with what the channel model expects
    for the link's length (the nodes know the positions and the model), as a Beta prior: quality = (count + w x model) /
    (hello + w), ETX = 1 / quality. --prior auto (463): model = the mean delivery over the static shadowing and w = the weight
    of a Beta with the shadowing's spread, at most --hello beacons (short links lean on the model, long ones on the count);
    --prior W: model = the delivery at the mean path loss, fixed weight W (0: the count alone). Links are tried between nodes
    of one cell, and between nodes of adjacent cells up to twice the reliable range;
  3 link state: inside its cell every node sends an advertisement of its capability, its usable links inside the cell and its
    best link toward each adjacent cell. --flood all: every node of the cell resends each advertisement once; --flood cover
    (463): a node resends it only when one of its neighbours in the cell is neither the node it first heard it from nor linked
    to that node (the reports of both give both counts of that link). Either way every node ends with the same view of its
    cell (delivery over usable links taken as reliable; the run checks that every node got every advertisement);
  4 CL: on that view, least-ETX paths inside the cell; the CL is the node of highest capability among those whose mean ETX to
    the other nodes is within (1 + --near) of the least mean (chatlog 460); ties to the lower id;
  5 CGW: toward each adjacent cell, the usable link of best quality between a node of each cell, ties to the shorter link, then
    the higher sum of capabilities, then the lower ids; both cells hold the same links, qualities and positions, so both
    choose the same pair;
  6 clusters and CH (465): the base station runs the CH choice of chatlog 459-463 (uav-l2/tools/partition.py with the cells
    holding a strong node as candidates, the number of clusters and the seed of forest_map.py) on the graph of the CGW pairs,
    so two adjacent cells without one are not linked and every cluster is in one piece over CGW pairs. In each centre cell
    the CH is the CL when the CL is a strong node, else the node the CL rule picks among the strong nodes alone, which also
    takes the CL role of the cell (463). forest_map.py's clusters only group the node files (and so the node ids);
  7 routing table: every node's next hop, hop count and ETX toward the CL and toward each CGW of its cell (one row per CGW and
    the adjacent cell it serves), on least-ETX paths inside the cell.
Also measures the true gathering cost of each CL: the mean over the other nodes of the true ETX (1 / the channel's delivery
ratio) summed along the planned routes, against the least such mean any node of the cell gets on true least-ETX paths (the
oracle); the same for the node most central on the estimates (central_true_ratio, capability aside). Writes OUT_DIR/<map>-cells.csv
(per cell), <map>-cgw.csv (per adjacent cell pair), <map>-clusters.csv (q, r, cluster), <map>-ch.csv (per cluster),
<map>-routes.csv (the routing tables: node, q, r, role CL or CGW, dest, toward_q, toward_r (the cell the CGW leads to; the
node's own cell for the CL), next (-1 at the destination), hops, etx), <map>-cells.json (summary: frames by step, checks).
"""
import argparse, collections, csv, json, math, os, random, sys
from collections import deque

import numpy as np
from scipy.sparse.csgraph import shortest_path
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, f"{HERE}/../../../uav-l2/tools"]
import g2g_forest as G  # noqa: E402
from p0_tsch import link_prr, load_params  # noqa: E402
from partition import partition  # noqa: E402

NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
PAYLOAD = 100   # bytes of an 802.15.4 frame left for an advertisement or a report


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


def cover_tx(J, nbr):
    """Transmissions to spread each node's advertisement over a cell with neighbour-coverage resending, and whether all heard it.
    v knows whether its neighbour w is linked to the sender s: the reports of s and of w give both counts of that link."""
    tx, full = {}, True
    for u in J:
        got, parent, todo, n = {u}, {u: None}, deque([u]), 0
        while todo:
            v = todo.popleft()
            s = parent[v]
            if s is not None and not (nbr[v] - nbr[s] - {s}):
                continue
            n += 1
            for w in nbr[v]:
                if w not in got:
                    got.add(w); parent[w] = v; todo.append(w)
        tx[u] = n
        full &= len(got) == len(J)
    return tx, full


def prior(xy, ch, Pp, a, b, most):
    """What the channel model says of links (a, b) before any beacon (chatlog 463): the mean delivery over the static shadowing,
    and the weight, in beacons, of a Beta prior with that mean and the shadowing's spread (Gauss-Hermite), at most `most`."""
    z, w = np.polynomial.hermite_e.hermegauss(16)
    w = w / w.sum()
    d = np.linalg.norm(xy[a] - xy[b], axis=-1)
    prx = Pp["radio"]["tx_power_dBm"] - (ch["pl0"] + 10 * ch["n"] * np.log10(np.maximum(d, 1.0)))
    p = np.exp(-10 ** ((Pp["radio"]["sens_dBm"] - prx[:, None] + ch["sigma"] * z) / 10))
    m = p @ w
    v = (p * p) @ w - m * m
    n0 = np.where(v > 1e-12, m * (1 - m) / np.maximum(v, 1e-12) - 1, np.inf)
    return m, np.clip(n0, 0, most)


def walk(pred, c, i, W=None):
    """Hops from i to c along the planned least-ETX paths (pred), and the sum of the link weights W on the way."""
    hop, k, cost = 0, i, 0.0
    while k != c and pred[c, k] >= 0:
        nxt = pred[c, k]
        cost += W[k, nxt] if W is not None else 0.0
        k, hop = nxt, hop + 1
    return (hop, cost) if k == c else (-1, math.inf)


def central(J, cap, mean, pool, near):
    """The CL rule (chatlog 460): highest capability among the nodes of pool whose mean ETX is within (1 + near) of the least."""
    lo = mean[pool].min()
    return max((i for i in pool if mean[i] <= (1 + near) * lo), key=lambda i: (cap[J[i]], -J[i])), lo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work"); ap.add_argument("out")
    ap.add_argument("--hello", type=int, default=8)
    ap.add_argument("--usable", type=float, default=0.25)
    ap.add_argument("--near", type=float, default=0.1)
    ap.add_argument("--prior", default="auto", help="auto, or a fixed weight in beacons on the delivery at the mean path loss")
    ap.add_argument("--flood", choices=("cover", "all"), default="cover")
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
    adj = np.array([tuple(d) in NB for d in (cb - ca).tolist()]) & ~same
    d = np.linalg.norm(xy[P[:, 0]] - xy[P[:, 1]], axis=1)
    keep = same | (adj & (d <= 2 * rl))
    P, same, d = P[keep], same[keep], d[keep]
    Pp = load_params(A.params)
    prr = link_prr(xy, ch, Pp, A.seed, True)(P[:, 0], P[:, 1])       # the channel, with the static shadowing of each pair
    if A.prior == "auto":   # what the nodes expect from the length alone, and how much to trust it
        model, w0 = prior(xy, ch, Pp, P[:, 0], P[:, 1], A.hello)
    else:
        model, w0 = link_prr(xy, ch, Pp, A.seed, False)(P[:, 0], P[:, 1]), float(A.prior)
    rng = np.random.default_rng(A.seed)
    n_ab, n_ba = rng.binomial(A.hello, prr), rng.binomial(A.hello, prr)
    heard = np.minimum(n_ab, n_ba)
    use = heard >= A.usable * A.hello
    qual = (heard + w0 * model) / (A.hello + w0)
    thr = A.usable * A.hello   # a report lists the neighbours heard at least this often: no other link can be usable
    nheard = np.bincount(P[:, 1], weights=(n_ab >= thr), minlength=N) + np.bincount(P[:, 0], weights=(n_ba >= thr), minlength=N)
    report_frames = np.ceil((8 + 3 * nheard) / PAYLOAD).astype(int)

    # 3 link state: advertisement of each node = capability, usable links in the cell, best link toward each adjacent cell
    inner, best_out = collections.defaultdict(int), collections.defaultdict(set)
    nbr = collections.defaultdict(set)
    link = collections.defaultdict(list)
    for (a, b), s_, u, q, p_ in zip(P, same, use, qual, prr):
        if not u:
            continue
        if s_:
            inner[a] += 1; inner[b] += 1
            nbr[a].add(b); nbr[b].add(a)
            link[cell[a]].append((a, b, 1 / q, 1 / p_))
        else:
            best_out[a].add(cell[b]); best_out[b].add(cell[a])
    adv_bytes = np.array([8 + 3 * (inner[j] + len(best_out[j])) for j in range(N)])
    adv_frames = np.ceil(adv_bytes / PAYLOAD).astype(int)
    lsa_all = sum(len(J) * int(adv_frames[J].sum()) for J in by.values())
    lsa_cover, covered = 0, True
    for J in by.values():
        tx, full = cover_tx(J, nbr)
        lsa_cover += sum(tx[u] * int(adv_frames[u]) for u in J)
        covered &= full
    lsa = lsa_cover if A.flood == "cover" else lsa_all

    # 4 CL, cell by cell, on the cell's view
    views, CL, split = {}, {}, 0
    for h, J in sorted(by.items()):
        idx = {j: i for i, j in enumerate(J)}
        M, T = np.zeros((len(J), len(J))), np.zeros((len(J), len(J)))
        for a, b, w, t in link[h]:
            M[idx[a], idx[b]] = M[idx[b], idx[a]] = w
            T[idx[a], idx[b]] = T[idx[b], idx[a]] = t
        E, pred = shortest_path(M, directed=False, return_predecessors=True)
        reach = np.isfinite(E).sum(axis=1)
        mean = np.where(reach > 1, np.where(np.isfinite(E), E, 0).sum(axis=1) / np.maximum(reach - 1, 1), np.inf)
        full = reach == len(J)
        pool = np.flatnonzero(full) if full.any() else np.arange(len(J))
        c, lo = central(J, cap, mean, pool, A.near)
        CL[h] = J[c]
        views[h] = (J, idx, E, pred, mean, lo, full, T, pool)
        split += int(not full.all())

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
                             quality=round(best[7], 3), metres=round(float(best[8]), 1)))
    cgw_nodes = collections.defaultdict(set)   # (CGW node, the adjacent cell it leads to)
    for g_ in grow:
        cgw_nodes[(g_["qA"], g_["rA"])].add((g_["gwA"], (g_["qB"], g_["rB"])))
        cgw_nodes[(g_["qB"], g_["rB"])].add((g_["gwB"], (g_["qA"], g_["rA"])))

    # 6 clusters and centre cells chosen by the base station on the graph of the CGW pairs (465); in each centre cell the CH is
    #   the CL if it is strong, else the CL rule run again over the strong nodes; the CH holds the CL role of its cell
    def connected(cells, cut):
        s0 = next(iter(cells)); seen, st = {s0}, [s0]
        while st:
            h = st.pop()
            for e in NB:
                n2 = (h[0] + e[0], h[1] + e[1])
                if n2 in cells and n2 not in seen and (h, n2) not in cut:
                    seen.add(n2); st.append(n2)
        return len(seen) == len(cells)

    linked = {((g_["qA"], g_["rA"]), (g_["qB"], g_["rB"])) for g_ in grow}
    cut = frozenset(x for a, b in pairs if (a, b) not in linked for x in ((a, b), (b, a)))
    assert connected(land, cut), "the cells are not all linked by CGW pairs"
    K = mj["clusters"]
    owner, med, rounds, _ = partition(land, math.ceil(len(land) / K), random.Random(json.load(open(f"{W}/forest.json"))["seed"]),
                                      cand={cell[j] for j in np.flatnonzero(cap > 0.5)}, k=K, cut=cut)
    clu = {h: i + 1 for h, i in owner.items()}
    for g_ in grow:
        g_["inter"] = int(clu[(g_["qA"], g_["rA"])] != clu[(g_["qB"], g_["rB"])])
    chrow, elected = [], dict(CL)
    for i, h in enumerate(med):
        k = i + 1
        J, idx, E, pred, mean, lo, full, T, pool = views[h]
        S = np.array([i for i in pool if cap[J[i]] > 0.5])
        c = CL[h] if cap[CL[h]] > 0.5 else J[central(J, cap, mean, S, A.near)[0]]
        CL[h] = c
        chrow.append(dict(cluster=k, q=h[0], r=h[1], node=c, cap=round(float(cap[c]), 4), was_cl=int(elected[h] == c),
                          in_cluster=int(clu[h] == k), bs_km=round(float(np.linalg.norm(xy[c] - np.array(mj["bs"]))) / 1e3, 2)))
    chcells = {(r["q"], r["r"]) for r in chrow}

    # 7 routing tables toward the CL and each CGW; the true gathering cost of the CL against the best node of the cell
    trow, crow = [], []
    for h, (J, idx, E, pred, mean, lo, full, T, pool) in sorted(views.items()):
        c = idx[CL[h]]
        Et = shortest_path(T, directed=False)[pool][:, pool]
        omean = float((Et.sum(axis=1) / max(len(pool) - 1, 1)).min())   # every node of pool reaches the others
        tcost = [walk(pred, c, i, T)[1] for i in pool if i != c]
        tmean = float(np.mean(tcost)) if tcost else 0.0
        b = pool[int(np.argmin(mean[pool]))]   # the most central node on the cell's estimates, capability aside
        bmean = float(np.mean([walk(pred, b, i, T)[1] for i in pool if i != b])) if len(pool) > 1 else 0.0
        for dst, role, tw in [(CL[h], "CL", h)] + [(g_, "CGW", t) for g_, t in sorted(cgw_nodes[h])]:
            k = idx[dst]
            for i, j in enumerate(J):
                hop = walk(pred, k, i)[0]
                trow.append((j, h, role, dst, tw, J[pred[k, i]] if hop > 0 else -1, hop,
                             float(E[i, k]) if hop >= 0 else math.inf))
        g = xy[J].mean(axis=0)
        crow.append(dict(q=h[0], r=h[1], cluster=clu[h], nodes=len(J), strong=int((cap[J] > 0.5).sum()), cl=J[c],
                         cl_strong=int(cap[J[c]] > 0.5), ch_cell=int(h in chcells), cl_changed_for_ch=int(elected[h] != CL[h]),
                         cl_mean_etx=round(float(mean[c]), 4), best_mean_etx=round(float(lo), 4),
                         true_cost=round(tmean, 4), true_best=round(float(omean), 4),
                         true_ratio=round(tmean / omean, 4) if omean > 0 else 1.0,
                         central_true_ratio=round(bmean / omean, 4) if omean > 0 else 1.0,
                         cl_to_centroid_m=round(float(np.linalg.norm(xy[J[c]] - g)), 1), connected=int(full.all())))

    with open(f"{A.out}/{name}-clusters.csv", "w") as f:
        f.write("q,r,cluster\n" + "".join(f"{h[0]},{h[1]},{clu[h]}\n" for h in sorted(clu)))
    for fn, rows_ in (("cells", crow), ("cgw", grow), ("ch", chrow)):
        with open(f"{A.out}/{name}-{fn}.csv", "w") as f:
            w = csv.DictWriter(f, fieldnames=list(rows_[0])); w.writeheader(); w.writerows(rows_)
    with open(f"{A.out}/{name}-routes.csv", "w") as f:
        f.write("node,q,r,role,dest,toward_q,toward_r,next,hops,etx\n")
        for j, h, role, dst, tw, nxt, hop, etx in trow:
            f.write(f"{j},{h[0]},{h[1]},{role},{dst},{tw[0]},{tw[1]},{nxt},{hop},{etx:.4f}\n")
    hops = np.array([t[6] for t in trow if t[2] == "CL"])
    hg = np.array([t[6] for t in trow if t[2] == "CGW"])
    cd = np.array([r["cl_to_centroid_m"] for r in crow])
    tr = np.array([r["true_ratio"] for r in crow])
    sizes = collections.Counter(clu.values())
    hello = N * A.hello + int(report_frames.sum())
    stats = lambda v: dict(median=round(float(np.median(v)), 4), p90=round(float(np.percentile(v, 90)), 4), max=round(float(v.max()), 4))
    summ = dict(map=name, R=R, nodes=N, cells=len(by), hello=A.hello, usable=A.usable, near=A.near, prior=A.prior, flood=A.flood,
                cells_match_coordinates=True, split_cells=split,
                links=dict(tried=len(P), usable=int(use.sum()), inner_usable=int((use & same).sum()),
                           etx_error=stats(np.abs(prr[use & same] / qual[use & same] - 1)),
                           prior_weight=stats(np.broadcast_to(w0, qual.shape)[use & same])),
                cl=dict(strong_share=round(float(np.mean([r["cl_strong"] for r in crow])), 3),
                        to_centroid_m=dict(median=round(float(np.median(cd)), 1), p90=round(float(np.percentile(cd, 90)), 1)),
                        true_ratio=stats(tr), true_ratio_ch_cells=stats(np.array([r["true_ratio"] for r in crow if r["ch_cell"]])),
                        central_true_ratio=stats(np.array([r["central_true_ratio"] for r in crow])),
                        cells_with_strong=int(sum(r["strong"] > 0 for r in crow))),
                hops_to_cl=dict(max=int(hops.max()), share_direct=round(float((hops == 1).sum() / max(1, (hops >= 1).sum())), 4),
                                unreached=int((hops < 0).sum())),
                hops_to_cgw=dict(max=int(hg.max()), share_direct=round(float((hg == 1).sum() / max(1, (hg >= 1).sum())), 4),
                                 unreached=int((hg < 0).sum())),
                cgw=dict(adjacent_pairs=len(pairs), with_cgw=len(grow), quality_median=round(float(np.median([g_["quality"] for g_ in grow])), 3),
                         quality_p10=round(float(np.percentile([g_["quality"] for g_ in grow], 10)), 3),
                         metres_median=round(float(np.median([g_["metres"] for g_ in grow])), 1),
                         per_cell_max=max(len(v) for v in cgw_nodes.values())),
                frames=dict(hello=hello, link_state=int(lsa), link_state_all=int(lsa_all), link_state_cover=int(lsa_cover),
                            cover_reaches_all=bool(covered), per_node=round((hello + lsa) / N, 1),
                            per_node_all=round((hello + lsa_all) / N, 1), report_frames=int(report_frames.sum()),
                            advert_bytes_median=float(np.median(adv_bytes)),
                            table_entries=len(trow)),
                ch=dict(clusters=len(chrow), sizes=[min(sizes.values()), max(sizes.values())], rounds=rounds,
                        pairs_without_cgw=len(cut) // 2,
                        connected=all(connected({h for h in clu if clu[h] == k}, cut) for k in sizes),
                        split_on_cgw_graph_before=sum(not connected({h for h in own if own[h] == k}, cut) for k in set(own.values())),
                        cells_moved=sum(clu[h] != own[h] for h in land),
                        all_in_cluster=all(r["in_cluster"] for r in chrow), was_cl=sum(r["was_cl"] for r in chrow),
                        bs_km=[min(r["bs_km"] for r in chrow), max(r["bs_km"] for r in chrow)]))
    json.dump(summ, open(f"{A.out}/{name}-cells.json", "w"), indent=1)
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
