"""Distributed cell formation of phase 0 (chatlog 459-460, improved in 463, 466, 467): every node finds its cell from its
coordinates, then the nodes of a cell build the cell (CL, the CGW toward each adjacent cell, routing tables) with one algorithm
that every node runs. The CH choice is a separate algorithm (p0_ch.py, chatlog 467) that starts from this one's output.

    python3 p0_cells.py WORK OUT_DIR [--hello 8] [--usable 0.25] [--near 0.1] [--near-strong 0.3] [--report-best 2]
                                     [--prior auto|W] [--flood cover|all] [--seed 1] [--loss [--reports 2] [--repair 3]]
                                     [--params energy_params.yaml] [--dump FILE.npz]

WORK: a folder of uav-l2/tools/forest_map.py --strong (nodes with their capability). The channel is the map's: mean path loss,
the static shadowing of each node pair (the draws of the ns-3 channel for --seed) and Rayleigh fading per frame
(p0_tsch.link_prr). Nodes are numbered by cell, then position, whatever forest_map.py's clusters (466), so the channel draws
do not change with the CH choice. Steps, the same in every node:
  1 cell: from its coordinates and the lattice every node knows (R, orientation, origin) the node computes its cell (q, r);
  2 hello: every node broadcasts --hello short beacons, then one neighbour report: the neighbours of its own and the adjacent
    cells it heard at least --usable x --hello times, with the counts; with --report-best m (467) only the m heard most in
    each adjacent cell (ties to the nearer). Both ends of a link then know both counts when each lists the other; a link is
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
    the other nodes is within (1 + --near) of the least mean (chatlog 460), a strong node (capability above 0.5) being eligible
    within (1 + --near-strong) (467: strong nodes go first); ties to the lower id;
  5 CGW: toward each adjacent cell, the usable link of best quality between a node of each cell, ties to the shorter link, then
    the higher sum of capabilities, then the lower ids; both cells hold the same links, qualities and positions, so both
    choose the same pair;
  6 routing table: every node's next hop, hop count and ETX toward the CL and toward each CGW of its cell (one row per CGW and
    the adjacent cell it serves), on least-ETX paths inside the cell. Every cell also names the node it would offer as CH if the CH
    choice made it a centre (ch_pick, 467): the CL if it is strong, else the node the CL rule picks among the strong nodes
    (-1: no strong node reaches every other).
Also measures the true gathering cost of each CL: the mean over the other nodes of the true ETX (1 / the channel's delivery
ratio) summed along the planned routes, against the least such mean any node of the cell gets on true least-ETX paths (the
oracle); the same for the node most central on the estimates (central_true_ratio, capability aside). Writes OUT_DIR/<map>-cells.csv
(per cell), <map>-cgw.csv (per adjacent cell pair), <map>-routes.csv (the routing tables: node, q, r, role CL or CGW, dest, toward_q, toward_r (the cell the CGW leads to; the
node's own cell for the CL), next (-1 at the destination), hops, etx), <map>-nodes.csv (node, x, y, q, r, cap: the numbering),
<map>-cells.json (summary: frames by step, checks; resilience: cells cut when their CL fails, CGW pairs with a node-disjoint
backup link). With --loss (466) the reports (sent --reports times, frame by frame) and the link-state flood with its repair
rounds (flood_lossy) lose frames at the channel's delivery ratio; a link counts only if both ends got the other's report;
the summary then also tells the nodes left without an advertisement, the cells where such a node computes another CL, the
node-CGW pairs it would miss, and the frames.
"""
import argparse, collections, csv, json, math, os, sys
from collections import deque

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components, shortest_path
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, f"{HERE}/../../../uav-l2/tools"]
import g2g_forest as G  # noqa: E402
from p0_tsch import link_prr, load_params  # noqa: E402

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


def best_m(recv, tcell, count, d, other, m):
    """--report-best (467): which entries a node keeps in its report toward each adjacent cell, the m it heard most (ties to
    the nearer, then the lower id). recv: the reporting node of each entry, tcell: the adjacent cell (an integer)."""
    order = np.lexsort((other, d, -count, tcell, recv))
    r, t = recv[order], tcell[order]
    start = np.ones(len(order), bool)
    start[1:] = (r[1:] != r[:-1]) | (t[1:] != t[:-1])
    first = np.maximum.accumulate(np.where(start, np.arange(len(order)), 0))
    keep = np.zeros(len(order), bool)
    keep[order] = np.arange(len(order)) - first < m
    return keep


def walk(pred, c, i, W=None):
    """Hops from i to c along the planned least-ETX paths (pred), and the sum of the link weights W on the way."""
    hop, k, cost = 0, i, 0.0
    while k != c and pred[c, k] >= 0:
        nxt = pred[c, k]
        cost += W[k, nxt] if W is not None else 0.0
        k, hop = nxt, hop + 1
    return (hop, cost) if k == c else (-1, math.inf)


def central(J, cap, mean, pool, near, near_strong):
    """The CL rule (chatlog 460, 467): highest capability among the nodes of pool whose mean ETX is within (1 + near) of the
    least, a strong node (capability above 0.5) being eligible within (1 + near_strong)."""
    lo = mean[pool].min()
    ok = [i for i in pool if mean[i] <= (1 + (near_strong if cap[J[i]] > 0.5 else near)) * lo]
    return max(ok, key=lambda i: (cap[J[i]], -J[i])), lo   # the most central node is always in ok


def elect(J, M, cap, near, near_strong):
    """Step 4 on a view of the cell: least-ETX paths over the link weights M (0: no link), the mean ETX of each node to the
    others it reaches, the pool of nodes reaching every other (all nodes if none does) and the CL index."""
    E, pred = shortest_path(M, directed=False, return_predecessors=True)
    reach = np.isfinite(E).sum(axis=1)
    mean = np.where(reach > 1, np.where(np.isfinite(E), E, 0).sum(axis=1) / np.maximum(reach - 1, 1), np.inf)
    full = reach == len(J)
    pool = np.flatnonzero(full) if full.any() else np.arange(len(J))
    c, lo = central(J, cap, mean, pool, near, near_strong)
    return c, lo, E, pred, mean, full, pool


def flood_lossy(Pm, U, frames, rng, rounds):
    """--loss (466): the advertisements of a cell's nodes spread with neighbour-coverage resending while every frame gets
    through at the channel's delivery ratio Pm (between nodes of the cell), in waves. A node that gets an advertisement
    resends it only when one of its neighbours is neither a node it heard it from in that wave nor a neighbour of one (from
    the neighbour reports it knows which nodes hear whom). Then up to --repair rounds: a node lacking advertisements of nodes
    it knows of (its neighbours, the neighbours listed in what it holds) sends a request (one frame); for each one missing,
    the neighbour that heard the request, holds it and has the best link to the requester sends it again. U: the usable
    links. Returns have[origin, node] and the frames of the flood and of the repair (`rounds` rounds at most)."""
    n = len(Pm)
    cover = U | np.eye(n, dtype=bool)   # cover[s]: s and the nodes that hear it
    have, sent = np.eye(n, dtype=bool), 0
    for u in range(n):
        q = Pm ** frames[u]
        front = np.array([u])
        while len(front):
            sent += len(front) * int(frames[u])
            heard = rng.random((len(front), n)) < q[front]   # heard[t, w]: w got it from transmitter front[t]
            got = ~have[u] & heard.any(axis=0)
            if not got.any():
                break
            have[u, got] = True
            nw = np.flatnonzero(got)
            covered = (heard[:, nw].T.astype(int) @ cover[front].astype(int)) > 0   # covered[w, x]
            front = nw[(U[nw] & ~covered).any(axis=1)]
    fixed = 0
    for _ in range(rounds):
        known = np.eye(n, dtype=bool) | U | ((U.T.astype(int) @ have.astype(int)) > 0)
        lack = known & ~have
        req = lack.any(axis=0)
        if not req.any():
            break
        fixed += int(req.sum())
        heard = (rng.random((n, n)) < Pm) & req[:, None]   # heard[v, w]: w heard v's request
        resp = {}
        for u, v in zip(*np.nonzero(lack)):
            by = np.flatnonzero(have[u] & heard[v])
            if len(by):
                resp.setdefault((u, int(by[np.argmax(Pm[by, v])])), None)
        for u, w in resp:
            fixed += int(frames[u])
            have[u] |= rng.random(n) < Pm[w] ** frames[u]
    return have, sent, fixed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work"); ap.add_argument("out")
    ap.add_argument("--hello", type=int, default=8)
    ap.add_argument("--usable", type=float, default=0.25)
    ap.add_argument("--near", type=float, default=0.1)
    ap.add_argument("--near-strong", type=float, default=0.3, help="window of a strong node in the CL rule (467)")
    ap.add_argument("--report-best", type=int, default=2, help="neighbours listed per adjacent cell in a report, 0: all (467)")
    ap.add_argument("--prior", default="auto", help="auto, or a fixed weight in beacons on the delivery at the mean path loss")
    ap.add_argument("--flood", choices=("cover", "all"), default="cover")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--loss", action="store_true", help="reports and advertisements get through at the channel's delivery ratio (466)")
    ap.add_argument("--reports", type=int, default=2, help="--loss: copies of each neighbour report")
    ap.add_argument("--repair", type=int, default=3, help="--loss: rounds of repair after the link-state flood")
    ap.add_argument("--params", default=f"{HERE}/energy_params.yaml")
    ap.add_argument("--dump", default="", help="also save what each step computed (links, flood, CL rule) to this .npz, for figures")
    ap.add_argument("--dump-counts", default="", help="also save the tried pairs and their beacon counts (a, b, n_ab, n_ba) to this "
                    "CSV, the inputs the C++ port of steps 2-6 is checked on (chatlog 497)")
    A = ap.parse_args()
    W, name = A.work.rstrip("/"), os.path.basename(A.work.rstrip("/"))
    os.makedirs(A.out, exist_ok=True)
    mj = json.load(open(f"{W}/map.json"))
    ch, R = mj["channel"], mj["R"]
    own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
    rows = [r for k in sorted(set(own.values())) for r in csv.DictReader(open(f"{W}/c{k}-nodesin.csv"))]
    rows.sort(key=lambda r: (int(r["q"]), int(r["r"]), float(r["x"]), float(r["y"])))   # ids by cell, not by cluster (466)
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
    if A.dump_counts:   # repr keeps every bit of the channel numbers
        with open(A.dump_counts, "w") as f:
            f.write("a,b,n_ab,n_ba,prr,model,w0\n" + "".join(
                f"{a},{b},{x},{y},{float(p_)!r},{float(m_)!r},{float(w_)!r}\n"
                for (a, b), x, y, p_, m_, w_ in zip(P, n_ab, n_ba, prr, model, np.broadcast_to(w0, prr.shape))))
    heard = np.minimum(n_ab, n_ba)
    use = heard >= A.usable * A.hello
    qual = (heard + w0 * model) / (A.hello + w0)
    thr = A.usable * A.hello   # a report lists the neighbours heard at least this often: no other link can be usable
    lab, lba = n_ba >= thr, n_ab >= thr   # a = P[:, 0] lists b, b = P[:, 1] lists a
    if A.report_best:   # 467: toward each adjacent cell a report keeps the best few; a cross link needs each end listed
        cid = {h: i for i, h in enumerate(sorted(by))}
        ci = np.array([cid[h] for h in cell])
        for recv, oth, cnt, lst in ((P[:, 0], P[:, 1], n_ba, lab), (P[:, 1], P[:, 0], n_ab, lba)):
            ix = np.flatnonzero(~same & lst)
            lst[ix] = best_m(recv[ix], ci[oth[ix]], cnt[ix], d[ix], oth[ix], A.report_best)
        use &= lab & lba
    nheard = np.bincount(P[:, 0], weights=lab, minlength=N) + np.bincount(P[:, 1], weights=lba, minlength=N)
    report_frames = np.ceil((8 + 3 * nheard) / PAYLOAD).astype(int)
    rng_l = np.random.default_rng(A.seed + 1000)
    if A.loss:   # 466: a node knows both counts of a link only if it got the other end's report
        p1 = 1 - (1 - prr) ** A.reports          # a frame gets through in one of the copies at least
        rep = (rng_l.random(len(P)) < p1 ** report_frames[P[:, 0]]) & (rng_l.random(len(P)) < p1 ** report_frames[P[:, 1]])
        lost_links = int((use & ~rep).sum())
        use = use & rep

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
    if A.loss:   # 466: the flood and its repair with frames lost, cell by cell
        pp = {(a, b): p_ for (a, b), s_, p_ in zip(P, same, prr) if s_}
        haves, flood_l, repair_l = {}, 0, 0
        for h, J in sorted(by.items()):
            ix = {j: i for i, j in enumerate(J)}
            Pm, U = np.zeros((len(J), len(J))), np.zeros((len(J), len(J)), bool)
            for (a, b) in ((a, b) for a in J for b in J if a < b and (a, b) in pp):
                Pm[ix[a], ix[b]] = Pm[ix[b], ix[a]] = pp[(a, b)]
                U[ix[a], ix[b]] = U[ix[b], ix[a]] = b in nbr[a]
            haves[h], f1, f2 = flood_lossy(Pm, U, adv_frames[J], rng_l, A.repair)
            flood_l, repair_l = flood_l + f1, repair_l + f2

    # 4 CL, cell by cell, on the cell's view
    views, CL, split, Ms = {}, {}, 0, {}
    for h, J in sorted(by.items()):
        idx = {j: i for i, j in enumerate(J)}
        M, T = np.zeros((len(J), len(J))), np.zeros((len(J), len(J)))
        for a, b, w, t in link[h]:
            M[idx[a], idx[b]] = M[idx[b], idx[a]] = w
            T[idx[a], idx[b]] = T[idx[b], idx[a]] = t
        c, lo, E, pred, mean, full, pool = elect(J, M, cap, A.near, A.near_strong)
        CL[h], Ms[h] = J[c], M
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

    if A.loss:   # 466: does every node of a cell reach the same CL and the same CGWs on what it holds?
        cl_split, gw_miss, incomplete, before = 0, 0, 0, 0
        for h, J in sorted(by.items()):
            have, ix = haves[h], {j: i for i, j in enumerate(J)}
            miss = ~have.all(axis=0)
            incomplete += int(miss.sum())
            cl_split += any(J[elect(J, Ms[h] * (have[:, v][:, None] & have[:, v][None, :]), cap, A.near, A.near_strong)[0]] != CL[h]
                            for v in np.flatnonzero(miss))
            gw_miss += sum(int((~have[ix[g]]).sum()) for g, t in cgw_nodes[h])

    pieces_ = connected_components(csr_matrix(([1] * len(grow), ([sorted(land).index((g_["qA"], g_["rA"])) for g_ in grow],
                                                                  [sorted(land).index((g_["qB"], g_["rB"])) for g_ in grow])),
                                              shape=(len(land), len(land))), directed=False)[0]   # pieces of the CGW graph

    # 6 routing tables toward the CL and each CGW; the true gathering cost of the CL against the best node of the cell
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
        S_ = np.array([i for i in pool if cap[J[i]] > 0.5])   # 467: the node this cell offers as CH, if it is chosen as a centre
        pick = J[c] if cap[J[c]] > 0.5 else (J[central(J, cap, mean, S_, A.near, A.near_strong)[0]] if len(S_) else -1)
        crow.append(dict(q=h[0], r=h[1], nodes=len(J), strong=int((cap[J] > 0.5).sum()), cl=J[c], cl_strong=int(cap[J[c]] > 0.5),
                         ch_pick=pick,
                         cl_mean_etx=round(float(mean[c]), 4), best_mean_etx=round(float(lo), 4),
                         true_cost=round(tmean, 4), true_best=round(float(omean), 4),
                         true_ratio=round(tmean / omean, 4) if omean > 0 else 1.0,
                         central_true_ratio=round(bmean / omean, 4) if omean > 0 else 1.0,
                         cl_to_centroid_m=round(float(np.linalg.norm(xy[J[c]] - g)), 1), connected=int(full.all())))

    with open(f"{A.out}/{name}-nodes.csv", "w") as f:
        f.write("node,x,y,q,r,cap\n" + "".join(f"{j},{x:.3f},{y:.3f},{h[0]},{h[1]},{c:.6g}\n"
                                                for j, ((x, y), h, c) in enumerate(zip(xy, cell, cap))))
    for fn, rows_ in (("cells", crow), ("cgw", grow)):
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
    cl_cut = 0   # 466: cells whose other nodes fall apart when the final CL fails
    for h, J in by.items():
        if len(J) >= 3:
            keep_ = [i for i, j in enumerate(J) if j != CL[h]]
            cl_cut += connected_components(csr_matrix(Ms[h][np.ix_(keep_, keep_)] > 0), directed=False)[0] > 1
    backup = sum(any(x != g_["gwA"] and y != g_["gwB"] for *_, x, y, q, dd in cand[((g_["qA"], g_["rA"]), (g_["qB"], g_["rB"]))])
                 for g_ in grow)   # a usable cross link sharing neither node of the CGW pair
    hello = N * A.hello + int(report_frames.sum())
    stats = lambda v: dict(median=round(float(np.median(v)), 4), p90=round(float(np.percentile(v, 90)), 4), max=round(float(v.max()), 4))
    summ = dict(map=name, R=R, nodes=N, cells=len(by), hello=A.hello, usable=A.usable, near=A.near, near_strong=A.near_strong,
                report_best=A.report_best, prior=A.prior, flood=A.flood,
                cells_match_coordinates=True, split_cells=split,
                links=dict(tried=len(P), usable=int(use.sum()), inner_usable=int((use & same).sum()),
                           etx_error=stats(np.abs(prr[use & same] / qual[use & same] - 1)),
                           prior_weight=stats(np.broadcast_to(w0, qual.shape)[use & same])),
                cl=dict(strong_share=round(float(np.mean([r["cl_strong"] for r in crow])), 3),
                        to_centroid_m=dict(median=round(float(np.median(cd)), 1), p90=round(float(np.percentile(cd, 90)), 1)),
                        true_ratio=stats(tr),
                        central_true_ratio=stats(np.array([r["central_true_ratio"] for r in crow])),
                        cells_with_strong=int(sum(r["strong"] > 0 for r in crow))),
                hops_to_cl=dict(max=int(hops.max()), share_direct=round(float((hops == 1).sum() / max(1, (hops >= 1).sum())), 4),
                                unreached=int((hops < 0).sum())),
                hops_to_cgw=dict(max=int(hg.max()), share_direct=round(float((hg == 1).sum() / max(1, (hg >= 1).sum())), 4),
                                 unreached=int((hg < 0).sum())),
                cgw=dict(adjacent_pairs=len(pairs), with_cgw=len(grow), quality_median=round(float(np.median([g_["quality"] for g_ in grow])), 3),
                         quality_p10=round(float(np.percentile([g_["quality"] for g_ in grow], 10)), 3),
                         metres_median=round(float(np.median([g_["metres"] for g_ in grow])), 1),
                         per_cell_max=max(len(v) for v in cgw_nodes.values()), graph_pieces=int(pieces_)),
                frames=dict(hello=hello, link_state=int(lsa), link_state_all=int(lsa_all), link_state_cover=int(lsa_cover),
                            cover_reaches_all=bool(covered), per_node=round((hello + lsa) / N, 1),
                            per_node_all=round((hello + lsa_all) / N, 1), report_frames=int(report_frames.sum()),
                            advert_bytes_median=float(np.median(adv_bytes)),
                            table_entries=len(trow)),
                resilience=dict(cells=len(by), cells_up_to_3_nodes=sum(len(J) <= 3 for J in by.values()),
                                nodes_per_cell_min=min(len(J) for J in by.values()), cl_cut_vertex_cells=int(cl_cut),
                                cgw_pairs=len(grow), cgw_pairs_with_backup=int(backup)),
                **({"loss": dict(reports=A.reports, repair=A.repair, links_lost_with_reports=lost_links,
                                 report_frames=int(A.reports * report_frames.sum()),
                                 flood_frames=int(flood_l), repair_frames=int(repair_l),
                                 per_node=round((N * A.hello + A.reports * report_frames.sum() + flood_l + repair_l) / N, 1),
                                 nodes_missing_an_advertisement=incomplete, cells_cl_differs=int(cl_split),
                                 node_cgw_misses=int(gw_miss))} if A.loss else {}))
    json.dump(summ, open(f"{A.out}/{name}-cells.json", "w"), indent=1)
    if A.dump:   # what each step computed, for the step figures (fig_cells_1207.py); the outputs above do not change
        mean_all, pool_all = np.full(N, np.inf), np.zeros(N, bool)
        for h, (J, idx, E, pred, mean, lo, full, T, pool) in views.items():
            mean_all[J] = mean
            pool_all[np.array(J)[pool]] = True
        np.savez_compressed(A.dump, xy=xy, cap=cap, cell=np.array(cell), P=P, same=same, use=use, qual=qual, heard=heard, prr=prr,
                            mean=mean_all, pool=pool_all, cl=np.array([CL[h] for h in sorted(by)]), cells=np.array(sorted(by)),
                            adv_frames=adv_frames, R=R)
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
