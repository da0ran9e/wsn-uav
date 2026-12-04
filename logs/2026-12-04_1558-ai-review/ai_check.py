"""Checks of p0_ai.py (chatlog 450) against the cells of chatlog 459-463, on the 12 near-even maps.
  graph: p0_ai links every two adjacent cells with devices; p0_cells.py gives the CGW pairs that exist (a usable link). Pairs
         without a CGW, p0_ai's weak pairs, and whether the AI cells of H = 5 still cover every cell in H hops on the CGW graph;
  hops:  the load model takes HE = 1.5 frames per packet in the end cells and HT = 1.7 in a transit cell (fitted at R = 100 m);
         the routing tables of p0_cells give node hops: between two CGWs of a cell (transit), node to CGW (source end), CGW to
         CL (destination end); cell hop length in metres;
  roles: AI cells of H = 5 that are also CH cells (the CH holds the CL role there since chatlog 463).
Usage: python3 ai_check.py FOREST_DIR (holds pl-*-disc, cells-priorauto/, ai463/)"""
import collections, csv, json, math, sys
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import shortest_path
sys.path[:0] = ["/home/user/wsn-uav/paper/j1/analysis", "/home/user/wsn-uav/uav-l2/tools"]
from p0_ai import Domain  # noqa: E402

F = sys.argv[1]
print("map            R    pairs noCGW weak | H5 global: AI uncovered_on_CGW_graph maxhop | cluster: AI uncovered | "
      "transit hops mean/p90, ETX | src->CGW hops, ETX | CGW->CL hops, ETX | CGW link ETX | m/cell-hop | AI∩CH global/cluster  CH cells")
for rho in (816, 400, 200, 100):
    for site in ("kego", "algonquin", "bausau"):
        m = f"pl-{site}-{rho}-disc"
        W = f"{F}/{m}"
        dom = Domain(W)
        R = json.load(open(f"{W}/map.json"))["R"]
        idx, N = dom.idx, len(dom.cells)
        cgr = list(csv.DictReader(open(f"{F}/cells-priorauto/{m}-cgw.csv")))
        cg = [((int(r["qA"]), int(r["rA"])), (int(r["qB"]), int(r["rB"])), int(r["gwA"]), int(r["gwB"])) for r in cgr]
        gw_etx = np.mean([1 / float(r["quality"]) for r in cgr])
        e = [(idx[a], idx[b]) for a, b, _, _ in cg if a in idx and b in idx]
        A = csr_matrix((np.ones(2 * len(e)), ([x for x, y in e] + [y for x, y in e], [y for x, y in e] + [x for x, y in e])), shape=(N, N))
        Dr = shortest_path(A, unweighted=True, directed=False)
        Dg, _ = dom.graph()
        out = []
        for v in ("global", "cluster"):
            S = [idx[(int(r["q"]), int(r["r"]))] for r in csv.DictReader(open(f"{F}/ai463/ai-{m}-{v}-H5.csv"))]
            dmin = Dr[S].min(axis=0)
            out.append((len(S), int((dmin > 5).sum()), dmin.max(), {dom.cells[i] for i in S}))
        # hops inside cells from the routing tables
        hop = {}
        cl_rows, gw_rows = collections.defaultdict(list), collections.defaultdict(list)
        for r in csv.DictReader(open(f"{F}/cells-priorauto/{m}-routes.csv")):
            j, h, k = int(r["node"]), (int(r["q"]), int(r["r"])), (int(r["hops"]), float(r["etx"]))
            if r["role"] == "CL":
                cl_rows[h].append((j, k))
            else:
                gw_rows[h].append((j, int(r["dest"]), k))
        gws = collections.defaultdict(set)
        for a, b, ga, gb in cg:
            gws[a].add(ga); gws[b].add(gb)
        tr, src, dst = [], [], []
        for h, rows in gw_rows.items():
            G = gws[h]
            by_dest = collections.defaultdict(list)
            for j, g, k in rows:
                by_dest[g].append(k)
                if j in G and g in G and j < g:
                    tr.append(k)
            src += [np.mean(v, axis=0) for v in by_dest.values()]
            dst += [k for j, k in cl_rows[h] if j in G]
        tr, src, dst = np.array(tr), np.array(src), np.array(dst)
        chc = {(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{F}/cells-priorauto/{m}-ch.csv"))}
        pairs = len(dom.edges)
        print(f"{site[:4]}-{rho:<4d}  {R:5.0f} {pairs:5d} {pairs - len(e):4d} {dom.weak:4d} | {out[0][0]:3d} {out[0][1]:4d} {out[0][2]:4.0f} | "
              f"{out[1][0]:3d} {out[1][1]:4d} | {tr[:, 0].mean():5.2f}/{np.percentile(tr[:, 0], 90):3.0f} etx {tr[:, 1].mean():4.2f}  "
              f"{src[:, 0].mean():5.2f} etx {src[:, 1].mean():4.2f}  {dst[:, 0].mean():5.2f} etx {dst[:, 1].mean():4.2f}  gw etx {gw_etx:4.2f}  "
              f"{math.sqrt(3) * R:6.0f} | {len(out[0][3] & chc):2d}/{len(out[1][3] & chc):2d}  {len(chc)}")
