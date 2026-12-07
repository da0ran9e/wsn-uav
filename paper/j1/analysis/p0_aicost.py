"""Layer 2 of phase 0, algorithm 3 (chatlog 473): the cost of the cooperation between the cells and their AI cell, i.e. of the
background flow of records (STATEMENT IV.5) for given AI cells (p0_aicells.py) and assignment (p0_aiassign.py), per node and
per medium, on the routing tables of p0_cells.py.

    python3 p0_aicost.py CELLS_DIR MAP OUT_DIR [--rho 1,5] [--fcam 0.3] [--routes straight|even]

Steps:
  1 rates: every device makes fcam x rho / 3600 records per second, 528 B each, i.e. 528 / 99 frames per record;
  2 cell paths: the records of a cell go along a shortest cell path to its AI cell, through cells of the same region when
    there is one (p0_aiassign.py makes sure there is); the flows toward one AI cell form a tree, built from the farthest cells
    in. --routes even (default): the cells of each ring, largest flow first, pick the next cell that so far carries the least
    flow, so the flow into the AI cell spreads over its CGW pairs (a cell can learn this from its neighbours' adverts);
    straight: the next cell is the one nearest the AI cell, as in p0_ai.py;
  3 node paths: inside a cell a flow follows the routing table of p0_cells.py: from each node of the cell to the CGW toward the
    next cell, from the CGW it came in by to that CGW, and in the AI cell to the CL, which is the AI node; between two cells
    it crosses their CGW link. A link of ETX e costs e attempts per frame;
  4 cost: per node, attempts sent, frames received and attempts heard without success, turned into joules a year with the TSCH
    slot energies of p0_energy.py (CC2652P, 3 V); per medium (a cell, or a CGW pair), the share of time busy at 6.5 ms per
    attempt (bg_load.py).
Writes OUT_DIR/<map>-aicost.csv (per node: node, q, r, role, attempts sent, frames received, attempts heard per record per
second of every device, and J a year at each rho) and <map>-aicost.json (summary).
"""
import argparse, collections, csv, json, math, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
from p0_ch import centre, load  # noqa: E402
from p0_energy import E_RX, E_RX_FAIL, E_TX, PKT, SIZE, TAU, YEAR  # noqa: E402


def tables(C, m):
    """Routing tables of p0_cells.py: (node, destination node) -> (next node, ETX to the destination); CGW pairs; CL per cell."""
    route = {}
    for r in csv.DictReader(open(f"{C}/{m}-routes.csv")):
        route[(int(r["node"]), int(r["dest"]))] = (int(r["next"]), float(r["etx"]))
    gw = {}
    for r in csv.DictReader(open(f"{C}/{m}-cgw.csv")):
        a, b, e = (int(r["qA"]), int(r["rA"])), (int(r["qB"]), int(r["rB"])), 1 / float(r["quality"])
        gw[(a, b)], gw[(b, a)] = (int(r["gwA"]), int(r["gwB"]), e), (int(r["gwB"]), int(r["gwA"]), e)
    members = collections.defaultdict(list)
    for r in csv.DictReader(open(f"{C}/{m}-nodes.csv")):
        members[(int(r["q"]), int(r["r"]))].append(int(r["node"]))
    return route, gw, members


def cost(C, m, A, x, adj, info, R, rule="even", trace=None, tree=None):
    """Steps 2-4 per unit rate (one frame per second from every device). Returns per-node attempts sent, frames received,
    attempts heard without success (dicts), per-medium attempts (dict), the cell path length of every cell. With trace (a node),
    also {"through": source cell -> frames per second of its records passing that node, "carried": cell -> frames per second it
    carries, on their way to that node, of records that pass it} (P0-DEV 9.9-9.10, the hot branch). tree, a dict, gets for every
    cell its next cell toward its AI cell (None in the AI cell) and the frames per second it carries (for figures)."""
    route, gw, members = tables(C, m)
    tx, rx, rxf, medium = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    through, carried = collections.Counter(), collections.Counter()

    def walk(cell, s, t, f):
        while s != t:
            nxt, e = route[(s, t)]
            e1 = max(e - (route[(nxt, t)][1] if nxt != t else 0.0), 1.0)
            tx[s] += f * e1; rx[nxt] += f; rxf[nxt] += f * (e1 - 1); medium[cell] += f * e1
            s = nxt

    hops = {}
    by = collections.defaultdict(list)
    for c, a in x.items():
        by[a].append(c)
    for a in sorted(by):
        d, todo = {a: 0}, collections.deque([a])
        while todo:
            h = todo.popleft()
            for g in adj[h]:
                if g not in d:
                    d[g] = d[h] + 1
                    todo.append(g)
        ca = centre(a, R)
        flow = collections.Counter({c: len(members[c]) for c in by[a]})
        nxt = {}
        for L in range(max(d[c] for c in by[a]), 0, -1):
            for c in sorted((c for c in flow if d[c] == L), key=lambda c: (-flow[c], c)):
                opts = [g for g in adj[c] if d.get(g) == L - 1]
                opts = [g for g in opts if x.get(g) == a] or opts   # stay inside the region when it holds such a cell
                key = (lambda g: (math.dist(centre(g, R), ca), g)) if rule == "straight" else (lambda g: (flow[g], math.dist(centre(g, R), ca), g))
                nxt[c] = min(opts, key=key)
                flow[nxt[c]] += flow[c]
        if tree is not None:
            tree.update({c: (nxt.get(c), flow[c]) for c in flow})
        inflow = collections.defaultdict(lambda: collections.Counter())   # cell -> {entry node: frames per second}
        cells = set(flow)
        for c in by[a]:
            hops[c] = d[c]
        for c in by[a]:
            for j in members[c]:
                inflow[c][j] += 1.0
        for c in sorted(cells, key=lambda c: -d[c]):
            if c == a:
                t = int(info[a]["cl"])
                for s, f in inflow[c].items():
                    walk(c, s, t, f)
                continue
            p = nxt[c]
            g_out, g_in, e = gw[(c, p)]
            tot = sum(inflow[c].values())
            for s, f in inflow[c].items():
                walk(c, s, g_out, f)
            tx[g_out] += tot * e; rx[g_in] += tot; rxf[g_in] += tot * (e - 1); medium[tuple(sorted((c, p)))] += tot * e
            inflow[p][g_in] += tot
        if trace is not None:
            for c0 in by[a]:                      # follow the records of every source cell on their own
                f0, c, ins, path, got = float(len(members[c0])), c0, {j: 1.0 for j in members[c0]}, [], 0.0
                while True:
                    path.append(c)
                    t = int(info[a]["cl"]) if c == a else gw[(c, nxt[c])][0]
                    for s0, f in ins.items():
                        u = s0
                        hit = u == trace
                        while u != t and not hit:
                            u = route[(u, t)][0]
                            hit = u == trace
                        if hit:
                            got += f
                    if got > 0 or c == a:
                        break
                    c, ins = nxt[c], {gw[(c, nxt[c])][1]: f0}   # the walk in the next cell starts at the CGW it came in by
                if got > 0:
                    through[c0] += got
                    for c1 in path:                   # every cell the records cross before the node carries them
                        carried[c1] += got
    if trace is not None:
        return tx, rx, rxf, medium, hops, dict(through=dict(through), carried=dict(carried))
    return tx, rx, rxf, medium, hops


def joules(tx, rx, rxf):
    """Joules a year per node at one frame per second from every device (step 4)."""
    return {j: (tx[j] * E_TX + rx[j] * E_RX + rxf[j] * E_RX_FAIL) * YEAR for j in set(tx) | set(rx)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cells_dir"); ap.add_argument("map"); ap.add_argument("out")
    ap.add_argument("--rho", default="1,5", help="people per hour per camera")
    ap.add_argument("--fcam", type=float, default=0.3)
    ap.add_argument("--routes", default="even", choices=("straight", "even"))
    a_ = ap.parse_args()
    C, m = a_.cells_dir.rstrip("/"), a_.map
    summ, info, cells, adj, cand, _ = load(C, m)
    A = sorted((int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{a_.out}/{m}-aicells.csv")))
    x = {(int(r["q"]), int(r["r"])): (int(r["ai_q"]), int(r["ai_r"])) for r in csv.DictReader(open(f"{a_.out}/{m}-aiassign.csv"))}
    tx, rx, rxf, medium, hops = cost(C, m, A, x, adj, info, summ["R"], a_.routes)
    rhos = [float(v) for v in a_.rho.split(",")]
    unit = {r: a_.fcam * r / 3600 * SIZE / PKT for r in rhos}   # frames per second per device
    ai_nodes = {int(info[a]["cl"]) for a in A}
    role = {}
    for c in cells:
        role[int(info[c]["cl"])] = "AI" if c in A else "CL"
    gws = {int(r["gwA"]) for r in csv.DictReader(open(f"{C}/{m}-cgw.csv"))} | {int(r["gwB"]) for r in csv.DictReader(open(f"{C}/{m}-cgw.csv"))}
    nodes = sorted(set(tx) | set(rx))
    J1 = joules(tx, rx, rxf)
    J = {r: {j: J1[j] * unit[r] for j in nodes} for r in rhos}
    where = {j: (int(rr["q"]), int(rr["r"])) for rr in csv.DictReader(open(f"{C}/{m}-nodes.csv")) for j in [int(rr["node"])]}
    with open(f"{a_.out}/{m}-aicost.csv", "w") as f:
        f.write("node,q,r,role,sent,received,heard_failed," + ",".join(f"J_rho{r:g}" for r in rhos) + "\n")
        for j in nodes:
            rl = role.get(j, "CGW" if j in gws else "other")
            f.write(f"{j},{where[j][0]},{where[j][1]},{rl},{tx[j]:.4f},{rx[j]:.4f},{rxf[j]:.4f}," +
                    ",".join(f"{J[r][j]:.1f}" for r in rhos) + "\n")
    load_ = collections.Counter()
    for c, a in x.items():
        load_[a] += int(info[c]["nodes"])
    relay = [j for j in nodes if j not in ai_nodes]
    top_m = max(medium, key=medium.get)
    N = sum(int(info[c]["nodes"]) for c in cells)
    s = dict(map=m, ai=len(A), devices=N, max_load=max(load_.values()), hops_mean=round(sum(int(info[c]["nodes"]) * h for c, h in hops.items()) / N, 3),
             attempts_per_frame=round(sum(tx.values()) / N, 3),
             **{f"rho{r:g}": dict(busy_max=round(medium[top_m] * unit[r] * TAU, 5), busy_where=str(top_m),
                                  relay_max_J=round(max(J[r][j] for j in relay), 1), relay_p99_J=round(float(np.percentile([J[r][j] for j in relay], 99)), 1),
                                  ai_max_J=round(max(J[r][j] for j in ai_nodes if j in J[r]), 1)) for r in rhos})
    json.dump(s, open(f"{a_.out}/{m}-aicost.json", "w"), indent=1)
    print(json.dumps(s))


if __name__ == "__main__":
    main()
