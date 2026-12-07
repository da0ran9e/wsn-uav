"""Layer 2 of phase 0, algorithm 2 (chatlog 473): assign every cell to one AI cell; the devices of the cell send their records
to the AI node of that cell (STATEMENT III.2, x_ca). Runs at the base station after algorithm 1 (p0_aicells.py), on the graph
of the CGW pairs (p0_cells.py).

    python3 p0_aiassign.py CELLS_DIR MAP OUT_DIR [--H 5] [--rounds 4] [--nearest] [--limit 60]

Steps:
  1 options: the AI cells within H cell hops of every cell; an AI cell keeps its own cell;
  2 lightest busiest AI cell: the whole-cell assignment that minimizes the most devices into one AI cell (MILP within 1 %;
    the options of each cell are few, so it is small). A cell may go to AI cell a only if one of its neighbours one hop nearer a
    also goes to a, so every region is in one piece and holds a shortest path from each of its cells to its AI cell;
  3 shortest: under that most, the assignment with the least device-weighted hops (MILP, same rules);
  4 by cost: --rounds times, algorithm 3 (p0_aicost.py) gives the yearly energy of the hottest node of every region (a relay or
    the AI node); each AI cell's devices are then weighted by that energy per device of its region (the geometric mean with
    the weight of the round before, to damp the swing) and steps 2-3 run again on the weighted devices, so a region whose flow
    funnels into few nodes takes fewer cells; the assignment whose hottest node is coolest is kept.
The records go along shortest cell paths inside the region (p0_aicost.py).
--nearest: every cell to its nearest AI cell (fewer hops, then the nearer cell centre), as p0_ai.py does (the baseline).
Reads OUT_DIR/<map>-aicells.csv. Writes OUT_DIR/<map>-aiassign.csv (q, r, ai_q, ai_r, hops, devices) and <map>-aiassign.json.
"""
import argparse, collections, csv, json, math, os, sys, time

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
from p0_ch import centre, hops_from, load  # noqa: E402
from p0_aicells import balls  # noqa: E402
from p0_aicost import cost, joules, tables  # noqa: E402

GAP = 1e-2   # relative MILP gap accepted in steps 2 and 3


def solve(cells, n, pairs, hop, adj, limit, w=None, trace=None):
    """Steps 2-3 on the options `pairs` (cell, AI cell): cell -> AI cell, and the bound of step 2; w: weight of a device of each
    AI cell (step 4); trace, a list, gets the assignment after step 2 and after step 3 (for figures)."""
    ai = sorted({a for _, a in pairs})
    ic, ia, P = {c: k for k, c in enumerate(cells)}, {a: k for k, a in enumerate(ai)}, len(pairs)
    ip = {pr: k for k, pr in enumerate(pairs)}
    rows, cols, vals = [], [], []
    for p, (c, a) in enumerate(pairs):
        rows += [ic[c], len(cells) + ia[a]]; cols += [p, p]; vals += [1.0, float(n[c]) * (w[a] if w else 1.0)]
    rows += [len(cells) + k for k in range(len(ai))]; cols += [P] * len(ai); vals += [-1.0] * len(ai)
    r0 = len(cells) + len(ai)
    for p, (c, a) in enumerate(pairs):   # x_ca <= sum of x_ga over the neighbours g of c one hop nearer a
        if c != a:
            rows.append(r0); cols.append(p); vals.append(1.0)
            for g in adj[c]:
                if (g, a) in hop and hop[(g, a)] == hop[(c, a)] - 1:
                    rows.append(r0); cols.append(ip[(g, a)]); vals.append(-1.0)
            r0 += 1
    M = coo_matrix((vals, (rows, cols)), shape=(r0, P + 1)).tocsr()
    k = r0 - len(cells) - len(ai)
    lb = np.r_[np.ones(len(cells)), np.full(len(ai) + k, -np.inf)]
    ub = np.r_[np.ones(len(cells)), np.zeros(len(ai) + k)]
    integ = np.r_[np.ones(P), 0]
    own = np.array([float(c == a) for c, a in pairs])   # an AI cell keeps its own cell
    box = Bounds(np.r_[own, 0], np.r_[np.ones(P), np.inf])
    c1 = np.zeros(P + 1); c1[-1] = 1
    r1 = milp(c1, constraints=LinearConstraint(M, lb, ub), integrality=integ, bounds=box, options=dict(time_limit=limit, mip_rel_gap=GAP))
    L = math.ceil(r1.x[-1] - 1e-6) if w is None else r1.x[-1] * (1 + 1e-9)
    if trace is not None:
        trace.append(("step2", {c: a for (c, a), v in zip(pairs, r1.x[:P]) if v > 0.5}, L))
    c2 = np.r_[[n[c] * hop[(c, a)] for c, a in pairs], 0.0]
    box2 = Bounds(np.r_[own, 0], np.r_[np.ones(P), L])
    r2 = milp(c2, constraints=LinearConstraint(M, lb, ub), integrality=integ, bounds=box2, options=dict(time_limit=limit, mip_rel_gap=GAP))
    x = r2.x if r2.x is not None else r1.x
    if trace is not None:
        trace.append(("step3", {c: a for (c, a), v in zip(pairs, x[:P]) if v > 0.5}, L))
    return {c: a for (c, a), v in zip(pairs, x[:P]) if v > 0.5}, L, max(int(r1.status), int(r2.status))


def assign(cells, adj, n, A, H, R, nearest=False, limit=60.0, rounds=0, C=None, m=None, info=None, trace=None):
    """Steps 1-4 (or the nearest AI cell; step 4 needs the p0_cells.py output C, the map name m and the cell rows info).
    Returns cell -> AI cell, cell -> hops to it, and a summary. trace, a list, gets what each step computed (for figures):
    the options, the assignments of steps 2 and 3, and per round of step 4 the assignment, the hottest joules of each region
    and the weights."""
    ball = balls(cells, adj, H)
    hop = {(c, a): ball[c][a] for c in cells for a in A if a in ball[c]}
    s = {}
    if nearest:
        dist = {a: hops_from(a, set(cells), adj) for a in A}
        x = {}
        for c in cells:
            opts = [(dist[a][c] + 1e-6 * math.dist(centre(a, R), centre(c, R)), a) for a in A if c in dist[a]]
            if opts:
                x[c] = min(opts)[1]
        hop.update({(c, a): dist[a][c] for c, a in x.items()})
    else:
        opt = [c for c in cells if any((c, a) in hop for a in A)]
        if trace is not None:
            trace.append(("step1", {c: sorted(a for a in A if (c, a) in hop) for c in cells}))
        x, L, st = solve(opt, n, sorted(hop), hop, adj, limit, trace=trace)
        s = dict(bound=L, status=st)
        if rounds:
            members = tables(C, m)[2]
            peaks, best, w = [], None, None
            for k in range(rounds + 1):
                J = joules(*cost(C, m, A, x, adj, info, R)[:3])
                hot = collections.Counter()
                for c, a in x.items():
                    hot[a] = max([hot[a]] + [J[j] for j in members[c] if j in J])
                peaks.append(max(hot.values()))
                if trace is not None:
                    trace.append(("round", k, dict(x), dict(hot), dict(w) if w else None))
                if best is None or peaks[-1] < best[0]:
                    best = (peaks[-1], x, k)
                if k == rounds:
                    break
                ld = collections.Counter()
                for c, a in x.items():
                    ld[a] += n[c]
                w = {a: math.sqrt(w[a] * hot[a] / ld[a]) if w else hot[a] / ld[a] for a in A}
                x, _, st2 = solve(opt, n, sorted(hop), hop, adj, limit, w, trace=None)
                s["status"] = max(s["status"], st2)
            x = best[1]
            s.update(hottest_by_round=[round(p / peaks[0], 4) for p in peaks], kept_round=best[2])
    return x, {c: hop[(c, a)] for c, a in x.items()}, s


def regions_split(x, adj):
    """AI cells whose assigned cells are not in one piece over CGW pairs between them."""
    by = collections.defaultdict(set)
    for c, a in x.items():
        by[a].add(c)
    return sum(len(hops_from(a, cs, adj)) < len(cs) for a, cs in by.items())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cells_dir"); ap.add_argument("map"); ap.add_argument("out")
    ap.add_argument("--H", type=int, default=5)
    ap.add_argument("--rounds", type=int, default=4, help="rounds of step 4, 0: none")
    ap.add_argument("--nearest", action="store_true")
    ap.add_argument("--limit", type=float, default=60.0, help="time limit of one MILP, s")
    a_ = ap.parse_args()
    C, m = a_.cells_dir.rstrip("/"), a_.map
    summ, info, cells, adj, cand, _ = load(C, m)
    n = {c: int(info[c]["nodes"]) for c in cells}
    A = sorted((int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{a_.out}/{m}-aicells.csv")))
    t0 = time.time()
    x, hops, s = assign(cells, adj, n, A, a_.H, summ["R"], a_.nearest, a_.limit, a_.rounds, C, m, info)
    with open(f"{a_.out}/{m}-aiassign.csv", "w") as f:
        f.write("q,r,ai_q,ai_r,hops,devices\n" + "".join(f"{c[0]},{c[1]},{x[c][0]},{x[c][1]},{hops[c]},{n[c]}\n" for c in sorted(x)))
    load_ = collections.Counter()
    for c, a in x.items():
        load_[a] += n[c]
    N = sum(n.values())
    summ_ = dict(map=m, H=a_.H, mode="nearest" if a_.nearest else "balanced", ai=len(A), cells=len(cells), assigned=len(x),
                 max_load=max(load_.values()), mean_load=round(N / len(A), 1), ratio=round(max(load_.values()) / (N / len(A)), 3),
                 hops_mean=round(sum(n[c] * h for c, h in hops.items()) / N, 3), hops_max=max(hops.values()),
                 at_H=sum(h == a_.H for h in hops.values()), split_regions=regions_split(x, adj), **s,
                 seconds=round(time.time() - t0, 2))
    json.dump(summ_, open(f"{a_.out}/{m}-aiassign.json", "w"), indent=1)
    print(json.dumps(summ_))


if __name__ == "__main__":
    main()
