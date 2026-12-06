"""Chatlog 468: limits of the AI node choice as it is (p0_ai.py --cells, whole-area assignment, H = 5) on the 12 near-even maps,
seed 1, cells and clusters of chatlog 467. Per map: devices per AI cell under the nearest assignment (max / mean), the best
possible max over fractional assignments within H (LP) and over whole-cell assignments (MILP); cells exactly H hops away;
cells pushed beyond H by the loss of one CGW pair (worst pair) or of one AI node (worst AI node); CGW pairs of the AI cells
against the mean; regions of the nearest assignment that are not in one piece. Usage: python3 limits.py FOREST OUT.json"""
import collections, csv, json, math, sys

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

sys.path[:0] = ["/home/user/wsn-uav/paper/j1/analysis"]
from p0_ch import centre, hops_from, load  # noqa: E402

F, OUT = sys.argv[1:3]
H = 5
MAPS = [f"pl-{s}-{r}-disc" for r in (816, 400, 200, 100) for s in ("kego", "algonquin", "bausau")]


def multi_bfs(adj, src, cells):
    d, todo = {s: 0 for s in src}, collections.deque(src)
    while todo:
        h = todo.popleft()
        for g in adj[h]:
            if g in cells and g not in d:
                d[g] = d[h] + 1
                todo.append(g)
    return d


def minmax(cells, n, pairs, integral):
    """min L s.t. every cell to one AI cell within H, sum of devices into each AI cell <= L."""
    P = len(pairs); ai = sorted({a for _, a in pairs}); ia = {a: k for k, a in enumerate(ai)}; ic = {c: k for k, c in enumerate(cells)}
    rows, cols, vals = [], [], []
    for p, (c, a) in enumerate(pairs):
        rows += [ic[c], len(cells) + ia[a]]; cols += [p, p]; vals += [1.0, n[c]]
    for k in range(len(ai)):
        rows.append(len(cells) + k); cols.append(P); vals.append(-1.0)
    A = coo_matrix((vals, (rows, cols)), shape=(len(cells) + len(ai), P + 1)).tocsr()
    lb = np.r_[np.ones(len(cells)), -np.inf * np.ones(len(ai))]; ub = np.r_[np.ones(len(cells)), np.zeros(len(ai))]
    c = np.zeros(P + 1); c[-1] = 1
    r = milp(c, constraints=LinearConstraint(A, lb, ub), integrality=np.r_[np.ones(P) if integral else np.zeros(P), 0],
             bounds=Bounds(np.zeros(P + 1), np.r_[np.ones(P), np.inf]), options=dict(time_limit=60))
    return float(r.x[-1]) if r.x is not None else math.nan


rows = []
for m in MAPS:
    summ, info, cells, adj, cand, ph = load(f"{F}/c467ch-s1", m)
    R = summ["R"]; cs = set(cells)
    n = {h: int(info[h]["nodes"]) for h in cells}
    A = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{F}/ai468-s1/ai-{m}-global-H{H}.csv"))]
    dist = {a: hops_from(a, cs, adj) for a in A}
    near = {c: min((dist[a].get(c, math.inf) + 1e-6 * math.dist(centre(a, R), centre(c, R)), a) for a in A)[1] for c in cells}
    loads = collections.Counter()
    for c, a in near.items():
        loads[a] += n[c]
    N = sum(n.values())
    pairs = [(c, a) for c in cells for a in A if dist[a].get(c, math.inf) <= H]
    lp, ip = minmax(cells, n, pairs, False), minmax(cells, n, pairs, True)
    d0 = multi_bfs(adj, A, cs)
    atH = sum(1 for c in cells if d0[c] == H)
    worst_edge = 0
    for h in cells:
        for g in adj[h]:
            if h < g:
                adj[h].remove(g); adj[g].remove(h)
                d1 = multi_bfs(adj, A, cs)
                worst_edge = max(worst_edge, sum(1 for c in cells if d1.get(c, math.inf) > H))
                adj[h].append(g); adj[g].append(h); adj[h].sort(); adj[g].sort()
    worst_ai = max(sum(1 for c in cells if multi_bfs(adj, [b for b in A if b != a], cs).get(c, math.inf) > H) for a in A)
    split = sum(len(set(hops_from(a, {c for c in cells if near[c] == a}, adj))) < sum(1 for c in cells if near[c] == a) for a in A)
    deg = np.mean([len(adj[c]) for c in cells]); deg_ai = np.mean([len(adj[a]) for a in A])
    rows.append(dict(map=m, cells=len(cells), devices=N, ai=len(A), mean_load=round(N / len(A), 1), max_near=max(loads.values()),
                     ratio_near=round(max(loads.values()) / (N / len(A)), 3), max_lp=round(lp, 1), max_ip=ip,
                     ratio_ip=round(ip / (N / len(A)), 3), at_H=atH, worst_cgw_loss=worst_edge, worst_ai_loss=worst_ai,
                     deg_cells=round(float(deg), 2), deg_ai=round(float(deg_ai), 2), split_regions=split))
    print(rows[-1], flush=True)
json.dump(rows, open(OUT, "w"), indent=0)
