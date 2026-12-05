"""(P0) without the flight (chatlog 450): choose the AI cells from phase-0 data only, for AI nodes of type (b) (any cell).

    python3 p0_ai.py WORK OUT_DIR [--H 3,4,5,6,8,10] [--rho 1,5] [--fcam 0.3] [--umax 0.1] [--limit 300] [--cells DIR]

WORK: a forest mission folder after `mission.py --forest ... --phase0` (map.json, domain-cells.csv, clusters.csv,
c<k>-nodesin.csv); nothing of the tour or of River is read.

Cell graph (STATEMENT III.1.3): the land cells with devices; every two adjacent cells are linked by one gateway pair,
across cluster borders too. Pairs whose closest devices are farther apart than the 90 % link range R_L of the map's
channel (uav-l2/tools/g2g_forest.py) are counted as weak (on the three forest maps at most 150 m apart, about 0.77
delivery at the mean path loss).
For each hop limit H:
  global      the fewest AI cells such that every cell is within H hops of one (exact set cover, scipy milp / HiGHS),
              every cell assigned to its nearest AI cell anywhere in the domain (STATEMENT V.2);
  cluster     the same, with each cluster on its own (cells assigned inside their cluster, as K9's cc_select.py);
then, keeping the number, swaps of one AI cell for another that lower the busiest medium (ties: the hops weighted by
devices). Load model of bg_load.py (K9 B1): a cell's records follow the straightest shortest cell path to its AI cell,
HE frames per packet at both end cells, HT in the cells between, one on every gateway pair; TAU seconds per frame.
Busy share of a medium at rho people/h per camera: busy per unit rate x fcam x rho / 3600 x 528 B.
With --cells (chatlog 464), the base station chooses once the cells and clusters are built and the network has run for a
while, on what it has measured: DIR is the output of p0_cells.py for this map. The cell graph is then the CGW pairs that exist
(adjacent pairs without one are left out), and the load model takes the ETX of the routing tables instead of HE and HT: a
cell's own records cost the mean ETX from its nodes to the CGW toward the next cell (to the CL in the AI cell), a flow
crossing a cell the ETX between the CGW it enters by and the CGW it leaves by, a flow reaching the AI cell the ETX from the
entry CGW to the CL (the AI node, placed near the middle of the cell, holds the CL role), a gateway pair the ETX of its link.
An AI cell that is also the centre cell of a cluster gets its AI node as CH too (chatlog 464); the outputs mark those cells.
The clusters are then those p0_cells.py chose on the graph of the CGW pairs (chatlog 465), not those of forest_map.py.
Writes OUT_DIR/p0ai-<map>.csv (one row per variant and H) and ai-<map>-<variant>-H<H>.csv (q,r of the AI cells; with --cells
also ch, 1 where the AI node is the CH).
"""
import argparse, collections, csv, glob, json, math, os, sys, time

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import shortest_path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, f"{HERE}/../../../uav-l2/tools"]
from bg_load import HE, HT, PKT, TAU  # noqa: E402
import g2g_forest as G  # noqa: E402

NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
SIZE = 528


class Domain:
    def __init__(s, W, cells=None):
        ch = json.load(open(f"{W}/map.json"))["channel"]
        s.rl = G.link_range(ch["pl0"], ch["n"])
        s.cl = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
        pos = collections.defaultdict(list)
        for f in glob.glob(f"{W}/c*-nodesin.csv"):
            for r in csv.DictReader(open(f)):
                pos[(int(r["q"]), int(r["r"]))].append((float(r["x"]), float(r["y"])))
        s.cells = sorted(h for h in s.cl if pos[h])
        s.idx = {h: i for i, h in enumerate(s.cells)}
        s.n = np.array([len(pos[h]) for h in s.cells], float)
        cen = {(int(r["q"]), int(r["r"])): (float(r["cx"]), float(r["cy"])) for r in csv.DictReader(open(f"{W}/domain-cells.csv"))}
        s.xy = np.array([cen[h] for h in s.cells])
        s.edges, s.weak = [], 0
        for h in s.cells:
            P = np.array(pos[h])
            for d in NB[:3]:
                g = (h[0] + d[0], h[1] + d[1])
                if g in s.idx:
                    s.edges.append((s.idx[h], s.idx[g]))
                    s.weak += np.min(np.linalg.norm(P[:, None] - np.array(pos[g])[None], axis=2)) > s.rl
        s.src, s.ch = None, set()
        if cells:
            s.measured(cells, os.path.basename(W.rstrip("/")))

    def measured(s, C, name):
        """Chatlog 464: the graph of the CGW pairs that exist and the ETX inside every cell, from p0_cells.py's output C."""
        N = len(s.cells)
        s.dir = np.full((N, N), -1, int)   # dir[i, j]: the direction (index in NB) of the adjacent cell j seen from cell i
        for h, i in s.idx.items():
            for k, d in enumerate(NB):
                g = (h[0] + d[0], h[1] + d[1])
                if g in s.idx:
                    s.dir[i, s.idx[g]] = k
        s.gw = np.full((N, 6), np.nan)   # ETX of the CGW link toward each direction
        gw, edges = {}, []
        for r in csv.DictReader(open(f"{C}/{name}-cgw.csv")):
            a, b = (int(r["qA"]), int(r["rA"])), (int(r["qB"]), int(r["rB"]))
            if a in s.idx and b in s.idx:
                i, j = s.idx[a], s.idx[b]
                edges.append((i, j))
                gw[(i, j)], gw[(j, i)] = int(r["gwA"]), int(r["gwB"])
                s.gw[i, s.dir[i, j]] = s.gw[j, s.dir[j, i]] = 1 / float(r["quality"])
        s.weak, s.edges = len(s.edges) - len(edges), edges   # weak: adjacent pairs without a CGW
        s.src = np.full((N, 6), np.nan)     # mean ETX from the nodes of a cell to its CGW toward each direction
        s.tr = np.full((N, 6, 6), np.nan)   # ETX from the CGW toward one direction to the CGW toward another
        s.dst = np.full((N, 6), np.nan)     # ETX from the CGW toward a direction to the CL
        s.own = np.zeros(N)                 # mean ETX from the nodes of a cell to its CL
        serves = collections.defaultdict(list)   # CGW node: [(its cell, the direction it serves)]
        for (i, j), g in gw.items():
            serves[g].append((i, s.dir[i, j]))
        acc_src, acc_own = collections.defaultdict(list), collections.defaultdict(list)
        for r in csv.DictReader(open(f"{C}/{name}-routes.csv")):
            h = (int(r["q"]), int(r["r"]))
            if h not in s.idx:
                continue
            i, j, e = s.idx[h], int(r["node"]), float(r["etx"])
            if r["role"] == "CL":
                acc_own[i].append(e)
                for i2, k in serves.get(j, ()):
                    if i2 == i:
                        s.dst[i, k] = e
            else:
                t = (int(r["toward_q"]), int(r["toward_r"]))
                if t not in s.idx:
                    continue
                k_out = s.dir[i, s.idx[t]]
                acc_src[(i, k_out)].append(e)
                for i2, k_in in serves.get(j, ()):
                    if i2 == i:
                        s.tr[i, k_in, k_out] = e
        for (i, k), v in acc_src.items():
            s.src[i, k] = np.mean(v)
        for i, v in acc_own.items():
            s.own[i] = np.mean(v)
        has = np.isfinite(s.gw)
        assert (np.isfinite(s.src) == has).all() and (np.isfinite(s.dst) == has).all(), "a CGW without its routes"
        assert (np.isfinite(s.tr) == (has[:, :, None] & has[:, None, :])).all(), "two CGWs of a cell without a route"
        s.ch = {s.idx[(int(r["q"]), int(r["r"]))] for r in csv.DictReader(open(f"{C}/{name}-ch.csv"))}
        s.cl = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{C}/{name}-clusters.csv"))}

    def graph(s, members=None):
        """Hop matrix and straightest next-hop table over all cells, or over the cells `members` only."""
        keep = np.ones(len(s.cells), bool) if members is None else np.isin(np.arange(len(s.cells)), members)
        e = [(a, b) for a, b in s.edges if keep[a] and keep[b]]
        N = len(s.cells)
        A = csr_matrix((np.ones(2 * len(e)), ([a for a, b in e] + [b for a, b in e], [b for a, b in e] + [a for a, b in e])),
                       shape=(N, N))
        D = shortest_path(A, unweighted=True, directed=False)
        nbr = [[] for _ in range(N)]
        for a, b in e:
            nbr[a].append(b); nbr[b].append(a)
        nxt = np.full((N, N), -1, int)   # nxt[t, v]: the next cell from v toward t
        for t in np.flatnonzero(keep):
            for v in np.flatnonzero(np.isfinite(D[t]) & (D[t] > 0)):
                cand = [g for g in nbr[v] if D[t, g] == D[t, v] - 1]
                nxt[t, v] = min(cand, key=lambda g: np.linalg.norm(s.xy[g] - s.xy[t]))
        return D, nxt

    def load(s, S, D, nxt, cells):
        """Busy fraction per unit rate of the busiest medium, the farthest assignment, the devices into the busiest
        AI cell and the device-weighted hops, for AI cells S (indices) serving `cells`."""
        S, cells, N = np.array(sorted(S)), np.asarray(cells), len(s.cells)
        key = D[S][:, cells] + np.linalg.norm(s.xy[S][:, None] - s.xy[cells][None], axis=2) * 1e-6
        a = S[np.argmin(key, axis=0)]
        cellfr, ek, ev, into = np.zeros(N), [], [], []
        etx = s.src is not None   # measured costs (chatlog 464), else HE and HT
        for t in S:   # the flows toward t form a tree along nxt[t]; add them up level by level, farthest first
            src = cells[a == t]
            own = np.zeros(N); own[src] = s.n[src] / PKT
            f = own.copy()
            into.append(s.n[src].sum())
            for L in range(int(D[t, src].max()), 0, -1):
                x = np.flatnonzero((D[t] == L) & (f > 0))
                p = nxt[t, x]
                np.add.at(f, p, f[x])   # f[x] is complete: the cells farther out were added at the levels before
                ek.append(np.minimum(x, p) * N + np.maximum(x, p)); ev.append(f[x] * (s.gw[x, s.dir[x, p]] if etx else 1.0))
                if etx:
                    np.add.at(cellfr, x, own[x] * s.src[x, s.dir[x, p]])
                    end = p == t
                    np.add.at(cellfr, p[end], f[x[end]] * s.dst[p[end], s.dir[p[end], x[end]]])
                    pm, xm = p[~end], x[~end]
                    np.add.at(cellfr, pm, f[xm] * s.tr[pm, s.dir[pm, xm], s.dir[pm, nxt[t, pm]]])
            if etx:
                cellfr[t] += own[t] * s.own[t]
            else:
                cellfr += HE * own + HT * (f - own)
                cellfr[t] += (HE - HT) * (f[t] - own[t])   # the AI cell is an end cell for every flow it takes in
        ek, ev = np.concatenate(ek) if ek else np.zeros(0, int), np.concatenate(ev) if ev else np.zeros(0)
        edge = np.bincount(np.unique(ek, return_inverse=True)[1], weights=ev) if len(ek) else np.zeros(1)
        d = D[a, cells]
        return max(cellfr.max(), edge.max()) * TAU, int(d.max()), max(into), float((s.n[cells] * d).sum())


def min_cover(D, cells, H, limit):
    """Exact minimum set of AI cells within `cells` covering `cells` in H hops: (indices, solver status)."""
    cells = np.array(cells)
    A = (D[np.ix_(cells, cells)] <= H).astype(float)
    r = milp(np.ones(len(cells)), constraints=LinearConstraint(csr_matrix(A), lb=1, ub=np.inf),
             integrality=np.ones(len(cells)), bounds=Bounds(0, 1), options=dict(time_limit=limit))
    return [int(cells[i]) for i in np.flatnonzero(r.x > 0.5)], r.status, getattr(r, "mip_gap", 0.0)


def balance(dom, S, D, nxt, cells, H):
    """Swaps keeping the cover and the number of AI cells: lower busiest medium first, then device-weighted hops."""
    cells = np.array(cells)
    best = dom.load(S, D, nxt, cells)
    score = lambda r: (round(r[0], 12), r[3])
    better = True
    while better:
        better = False
        for i, x in enumerate(list(S)):
            rest = [y for y in S if y != x]
            cov = (D[np.ix_(rest, cells)] <= H).any(axis=0) if rest else np.zeros(len(cells), bool)
            need = cells[~cov]
            for y in cells[(D[x, cells] <= H)]:
                if y in S or (len(need) and not (D[y, need] <= H).all()):
                    continue
                T = rest + [int(y)]
                r = dom.load(T, D, nxt, cells)
                if score(r) < score(best):
                    S, best, better = T, r, True
                    break
            if better:
                break
    return sorted(S), best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work"); ap.add_argument("out")
    ap.add_argument("--H", default="3,4,5,6,8,10")
    ap.add_argument("--rho", default="1,5")
    ap.add_argument("--fcam", type=float, default=0.3)
    ap.add_argument("--umax", type=float, default=0.1)
    ap.add_argument("--limit", type=float, default=300.0, help="time limit of one MILP, s")
    ap.add_argument("--cells", default="", help="p0_cells.py output for this map: choose on what was measured (chatlog 464)")
    A = ap.parse_args()
    W = A.work.rstrip("/")
    name = os.path.basename(W)
    os.makedirs(A.out, exist_ok=True)
    dom = Domain(W, A.cells)
    print(f"{name}: {len(dom.cells)} cells, {int(dom.n.sum())} devices, {len(dom.edges)} cell links, {dom.weak} " +
          ("adjacent pairs without a CGW" if A.cells else f"weak (closest devices farther apart than R_L = {dom.rl:.0f} m)"))
    Dg, ng = dom.graph()
    clusters = collections.defaultdict(list)
    for h, i in dom.idx.items():
        clusters[dom.cl[h]].append(i)
    Dc, nc = {}, {}
    for k, mem in clusters.items():
        Dc[k], nc[k] = dom.graph(mem)
    rows = []
    rhos = [float(x) for x in A.rho.split(",")]
    for H in map(int, A.H.split(",")):
        t0 = time.time()
        S, st, gap = min_cover(Dg, range(len(dom.cells)), H, A.limit)
        m0 = dom.load(S, Dg, ng, np.arange(len(dom.cells)))
        S, r = balance(dom, S, Dg, ng, list(range(len(dom.cells))), H)
        res = {"global": (S, r, st, gap, m0[0])}
        Sc, worst, far, into, hops, stc, m0c = [], 0.0, 0, 0, 0.0, 0, 0.0
        for k, mem in clusters.items():
            s1, s2, _ = min_cover(Dc[k], mem, H, A.limit)
            stc = max(stc, s2)
            m0c = max(m0c, dom.load(s1, Dc[k], nc[k], np.array(mem))[0])
            s1, rk = balance(dom, s1, Dc[k], nc[k], mem, H)
            Sc += s1
            worst, far, into, hops = max(worst, rk[0]), max(far, rk[1]), max(into, rk[2]), hops + rk[3]
        res["cluster"] = (Sc, (worst, far, into, hops), stc, 0.0, m0c)
        for v, (S, r, st, gap, u0) in res.items():
            share = {rho: r[0] * A.fcam * rho / 3600 * SIZE for rho in rhos}
            rows.append(dict(variant=v, H=H, ai=len(S), status=st, busy_unit=r[0], busy_unit_before=u0, far=r[1],
                             devices_into_busiest=int(r[2]), mean_hops=r[3] / dom.n.sum(),
                             **{f"busy_rho{rho:g}": share[rho] for rho in rhos},
                             ok_umax=all(x <= A.umax for x in share.values()),
                             **({"ai_on_ch": len(set(S) & dom.ch)} if A.cells else {})))
            with open(f"{A.out}/ai-{name}-{v}-H{H}.csv", "w") as f:
                if A.cells:
                    f.write("q,r,ch\n" + "".join(f"{dom.cells[i][0]},{dom.cells[i][1]},{int(i in dom.ch)}\n" for i in sorted(S)))
                else:
                    f.write("q,r\n" + "".join(f"{dom.cells[i][0]},{dom.cells[i][1]}\n" for i in sorted(S)))
        print(f"H {H}: global {len(res['global'][0])} AI cells, per cluster {len(res['cluster'][0])} "
              f"({time.time() - t0:.0f} s)")
    with open(f"{A.out}/p0ai-{name}.csv", "w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main()
