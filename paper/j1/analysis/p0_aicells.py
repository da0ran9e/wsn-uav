"""Layer 2 of phase 0, algorithm 1 (chatlog 473): choose the AI cells, the cells that get an AI node. The base station chooses
once the cells and clusters are built and the network has run for a while (chatlog 464), on what it measured: the graph of
the CGW pairs and the devices of every cell (p0_cells.py), the clusters and CHs (p0_ch.py). Any cell with devices may hold an
AI node (type b, chatlog 449).

    python3 p0_aicells.py CELLS_DIR MAP OUT_DIR [--H 5] [--starts 8] [--limit 300] [--keep FILE]

Steps:
  1 balls: on the graph of the CGW pairs, the cells within H cell hops of every cell;
  2 fewest AI cells: in every piece of the graph, the smallest set of cells such that every cell of the piece is within H hops
    of one (set cover, solved exactly by MILP);
  3 spread: among the sets of that size, swaps of one AI cell for another cell that keep every cell covered, kept when they
    lower first the balance bound L (the most devices an AI cell must take when the devices of every cell may be split among the
    AI cells within H of it, an LP) and then the device-weighted hops to the nearest AI cell; for each AI cell in turn the best
    swap, until a whole round finds none;
  4 starts: steps 2-3 again from other smallest sets (the set cover with every cell's cost raised by a small random amount,
    too small to change the count), --starts sets in all; such a cover gets at most 60 s per piece, and a start whose cover is not
    found in time or has more AI cells than step 2 found is dropped (the raised costs make the MILP harder, e.g. at H = 3);
  5 pick: each distinct set is handed to algorithm 2 (p0_aiassign.py, with its cost rounds) and its assignment to algorithm 3
    (p0_aicost.py); the set whose hottest node (a relay or an AI node) spends least is kept, ties to the better step-3 score.
    The bound of step 3 is only a stand-in for that energy: the hottest node sits where the flow enters an AI cell.
--keep FILE: skip steps 2-3 and take the AI cells of FILE (q, r), e.g. those of p0_ai.py, to compare.
Writes OUT_DIR/<map>-aicells.csv (q, r, ch: 1 where the cell is the centre cell of a cluster, so its AI node is also the CH) and
<map>-aicells.json (summary).
"""
import argparse, collections, csv, json, os, sys, time

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix, csr_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
from p0_ch import hops_from, load  # noqa: E402


def balls(cells, adj, H):
    """cell -> {cell within H hops: hops}."""
    out = {}
    for c in cells:
        d, todo = {c: 0}, collections.deque([c])
        while todo:
            h = todo.popleft()
            if d[h] < H:
                for g in adj[h]:
                    if g not in d:
                        d[g] = d[h] + 1
                        todo.append(g)
        out[c] = d
    return out


def pieces(cells, adj):
    left, out = set(cells), []
    while left:
        p = set(hops_from(min(left), left, adj))
        out.append(sorted(p))
        left -= p
    return out


def cover(piece, ball, limit, rng=None):
    """Fewest cells of the piece covering it within H (exact set cover); with rng, costs raised by less than 1 / 2 in all."""
    ix = {c: k for k, c in enumerate(piece)}
    r, k = zip(*[(ix[c], ix[a]) for c in piece for a in ball[c]])
    A = csr_matrix((np.ones(len(r)), (r, k)), shape=(len(piece), len(piece)))
    cost = np.ones(len(piece)) + (rng.random(len(piece)) / (2 * len(piece)) if rng is not None else 0)
    res = milp(cost, constraints=LinearConstraint(A, lb=1, ub=np.inf), integrality=np.ones(len(piece)),
               bounds=Bounds(0, 1), options=dict(time_limit=limit))
    if res.x is None:
        return None, int(res.status)
    return [piece[k] for k in np.flatnonzero(res.x > 0.5)], int(res.status)


def bound(A, cells, n, ball):
    """Balance bound: the least possible max of devices into one AI cell, devices of a cell split freely among its AI cells within H."""
    A = set(A)
    pairs = [(c, a) for c in cells for a in ball[c] if a in A]
    ic, ia = {c: k for k, c in enumerate(cells)}, {a: k for k, a in enumerate(sorted(A))}
    P, rows, cols, vals = len(pairs), [], [], []
    for p, (c, a) in enumerate(pairs):
        rows.append(len(ia) + ic[c]); cols.append(p); vals.append(1.0)
        rows.append(ia[a]); cols.append(p); vals.append(float(n[c]))
    rows += list(range(len(ia))); cols += [P] * len(ia); vals += [-1.0] * len(ia)
    M = coo_matrix((vals, (rows, cols)), shape=(len(ia) + len(cells), P + 1)).tocsr()
    cost = np.zeros(P + 1); cost[-1] = 1
    r = linprog(cost, A_ub=M[:len(ia)], b_ub=np.zeros(len(ia)), A_eq=M[len(ia):], b_eq=np.ones(len(cells)),
                bounds=[(0, None)] * (P + 1), method="highs")
    return float(r.fun)


def spread_hops(A, cells, n, adj):
    """Device-weighted hops to the nearest AI cell."""
    d, todo = {a: 0 for a in A}, collections.deque(sorted(A))
    while todo:
        h = todo.popleft()
        for g in adj[h]:
            if g not in d:
                d[g] = d[h] + 1
                todo.append(g)
    return sum(n[c] * d[c] for c in cells)


def spread(A, cells, n, adj, ball, stats):
    """Step 3: swaps keeping the cover and the number of AI cells, lowering (balance bound, device-weighted hops)."""
    A = sorted(A)
    score = lambda S: (round(bound(S, cells, n, ball), 6), spread_hops(S, cells, n, adj))  # noqa: E731
    best = score(A)
    stats["bound_before"], stats["hops_before"] = best
    changed = True
    while changed:
        changed = False
        stats["rounds"] += 1
        for a in list(A):
            if a not in A:
                continue
            rest = [b for b in A if b != a]
            need = [c for c in cells if not any(b in ball[c] for b in rest)]
            opts = set(ball[need[0]]) if need else set()
            for c in need[1:]:
                opts &= set(ball[c])
            top = None
            for b in sorted(opts - set(A)):
                s = score(rest + [b])
                stats["tried"] += 1
                if s < best and (top is None or s < top[0]):
                    top = (s, b)
            if top:
                best, A = top[0], sorted(rest + [top[1]])
                stats["swaps"] += 1
                changed = True
    return A, best


def choose(cells, adj, n, H, starts=8, limit=300.0, judge=None):
    """Steps 1-5 (step 5 when judge, a function of the AI cells giving the hottest node's joules, is given). Returns the AI cells
    and a summary."""
    ball, parts = balls(cells, adj, H), pieces(cells, adj)
    results, dropped = [], 0
    for k in range(starts):
        rng = np.random.default_rng(k) if k else None
        stats = collections.Counter()
        A, status = [], 0
        for p in parts:
            s, st = cover(p, ball, limit if k == 0 else min(limit, 60.0), rng)
            if s is None:
                break
            A += s
            status = max(status, st)
        if s is None or (k and len(A) > results[0][2]["fewest"]):
            dropped += 1
            continue
        stats["fewest"], stats["status"] = len(A), status
        A, score = spread(A, cells, n, adj, ball, stats)
        results.append((score, A, stats))
    if judge is None:
        (L, hops), A, stats = min(results, key=lambda r: r[0])
        return A, dict(stats, bound=L, hops=hops, starts=starts, dropped=dropped, bounds_by_start=[r[0][0] for r in results])
    peak = {}
    for score, A, _ in results:
        if tuple(A) not in peak:
            peak[tuple(A)] = judge(A)
    k = min(range(len(results)), key=lambda k: (peak[tuple(results[k][1])], results[k][0]))
    (L, hops), A, stats = results[k]
    top = min(peak.values())
    return A, dict(stats, bound=L, hops=hops, starts=starts, dropped=dropped, kept_start=k, bounds_by_start=[r[0][0] for r in results],
                   peak_by_start=[round(peak[tuple(r[1])] / top, 4) for r in results])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cells_dir"); ap.add_argument("map"); ap.add_argument("out")
    ap.add_argument("--H", type=int, default=5)
    ap.add_argument("--starts", type=int, default=8)
    ap.add_argument("--limit", type=float, default=300.0, help="time limit of one MILP, s")
    ap.add_argument("--keep", default="", help="take the AI cells of this file (q, r) instead of choosing")
    a_ = ap.parse_args()
    C, m = a_.cells_dir.rstrip("/"), a_.map
    os.makedirs(a_.out, exist_ok=True)
    summ, info, cells, adj, cand, _ = load(C, m)
    n = {c: int(info[c]["nodes"]) for c in cells}
    t0 = time.time()
    if a_.keep:
        A = sorted((int(r["q"]), int(r["r"])) for r in csv.DictReader(open(a_.keep)))
        ball = balls(cells, adj, a_.H)
        s = dict(kept=a_.keep, bound=bound(A, cells, n, ball), hops=spread_hops(A, cells, n, adj))
    else:
        from p0_aiassign import assign   # algorithms 2 and 3 judge the sets of step 5
        from p0_aicost import cost, joules

        def judge(A):
            x = assign(cells, adj, n, A, a_.H, summ["R"], rounds=4, C=C, m=m, info=info)[0]
            return max(joules(*cost(C, m, A, x, adj, info, summ["R"])[:3]).values())
        A, s = choose(cells, adj, n, a_.H, a_.starts, a_.limit, judge)
    ch = {(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{C}/{m}-ch.csv"))}
    with open(f"{a_.out}/{m}-aicells.csv", "w") as f:
        f.write("q,r,ch\n" + "".join(f"{a[0]},{a[1]},{int(a in ch)}\n" for a in A))
    N = sum(n.values())
    summ_ = dict(map=m, H=a_.H, cells=len(cells), devices=N, ai=len(A), ai_on_ch=sum(a in ch for a in A),
                 mean_load=round(N / len(A), 1) if A else 0.0, **{k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()},
                 seconds=round(time.time() - t0, 1))
    json.dump(summ_, open(f"{a_.out}/{m}-aicells.json", "w"), indent=1)
    print(json.dumps(summ_))


if __name__ == "__main__":
    main()
