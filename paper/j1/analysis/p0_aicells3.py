"""Layer 2 of phase 0, algorithm 1 as stated in P0-DEV 9.10 (chatlog 486-487): choose the AI cells. Two versions that differ only in
step 2: --version heuristic calls no solver in algorithm 1; --version solver finds the minimum covers with an MILP, the heuristic
being its fallback. p0_aicells.py and p0_aicells2.py stay as they are for comparison.

    python3 p0_aicells3.py CELLS_DIR MAP OUT_DIR [--version heuristic|solver] [--H 5] [--budget 10] [--extra 4] [--seed 1]

Concepts (P0-DEV 9.10): the range of a cell is the cells within H hops on the CGW pairs; a cover is a set of AI cells such that
every cell has one in its range; a cover-keeping swap replaces one AI cell by a cell within the range of every cell that only the
replaced one covered; the true score of a set runs algorithm 2 (p0_aiassign.py, 4 cost rounds) and algorithm 3 (p0_aicost.py) and
takes the yearly joules of the hottest node of the record flow at --rho; the hot AI cell is the AI cell of the region holding
that node; the hot branch is the cells whose records pass through it, each with the flow it carries on the way (algorithm 3, trace).
Steps:
  1 ranges and pieces: BFS from every cell up to H hops; pieces of the CGW graph. Step 2 runs per piece, the rest on the whole;
  2 heuristic: greedy (most uncovered cells, then most uncovered devices, then cell order), prune (reverse order of choice),
    merge pairs (two AI cells within 2H whose cells covered only by them are all in the range of one cell become that cell), all
    again --tries times with a random pick among the top 3 and a random prune order; among the smallest sets, keep in turn those
    differing from every kept set by 2 AI cells or more, up to --covers, then more from random chains of cover-keeping swaps;
    lower bound from disjoint cells (pairwise more than 2H apart, taken farthest first);
  2 solver: the heuristic cover (greedy, prune, merge); LP relaxation, rounded up, as the lower bound; equal: the heuristic is
    optimal. Otherwise the MILP with every variable costing 1 and at most (heuristic - 1) AI cells (scipy, no warm start:
    P0-DEV 9.10 gives this in place of highspy); infeasible: the heuristic is optimal; limit without solution: the heuristic.
    Every MILP stops at --nodes branch-and-bound nodes, so the sets do not depend on the load of the machine;
    Diverse covers: the number of AI cells fixed, a cut per cover found (at most its size - 2 of its cells again), solved again
    until --covers sets, infeasible or the limit; short, filled by swap chains as the heuristic;
  3 true score of the covers, keep the best (ties: fewer cells lost when one AI node fails, then less total energy);
  4 swaps around the hot spot: the cells within 2 hops of the hot AI cell that keep the cover, each scored; the best is kept if
    it lowers the hottest node; up to 3 rounds;
  5 budget: hottest node within --budget kJ a year: stop;
  6 add one AI cell: the 8 cells of the hot branch carrying most flow on its way to the hottest node (P0-DEV 9.9: the cells near
    the hot AI cell carry most), not AI cells yet, each scored, the best kept (even if it does not lower the hottest node, noted);
    back to step 4, then 5;
  7 stop after --extra added AI cells: the best set seen;
  8 redundancy: per AI cell, the cells with no other AI cell in range; the largest and the mean, for every row of the table.
Writes OUT_DIR/<map>-aicells3-<version>.csv (q, r, ch) and <map>-aicells3-<version>.json (summary, covers, table, times).
"""
import argparse, collections, csv, json, math, os, random, sys, time

import numpy as np
import scipy
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import csr_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
from p0_aicells import balls, pieces  # noqa: E402
from p0_aiassign import assign  # noqa: E402
from p0_aicost import cost, joules, tables  # noqa: E402
from p0_ch import load  # noqa: E402
from p0_energy import PKT, SIZE  # noqa: E402


class Piece:
    """One piece of the CGW graph: cells, ranges as a boolean matrix, devices."""

    def __init__(self, cells, ball, n):
        self.cells = sorted(cells)
        self.ix = {c: k for k, c in enumerate(self.cells)}
        N = len(self.cells)
        self.M = np.zeros((N, N), dtype=bool)
        for c in self.cells:
            self.M[self.ix[c], [self.ix[g] for g in ball[c]]] = True
        self.idx = [np.flatnonzero(self.M[k]) for k in range(N)]
        self.n = np.array([n[c] for c in self.cells], dtype=np.int64)

    def counts(self, S):
        return self.M[list(S)].sum(axis=0) if S else np.zeros(len(self.cells), dtype=np.int64)

    def is_cover(self, S):
        return bool(S) and bool(np.all(self.counts(S) >= 1))


def greedy(P, rng=None, top=3):
    """Step 2.1: most uncovered cells, then most uncovered devices, then cell order; with rng a random pick among the top 3."""
    N = len(P.cells)
    unc = np.ones(N, dtype=bool)
    gain = P.M.sum(axis=1).astype(np.int64)
    dev = P.M.astype(np.int64) @ P.n
    order = []
    while unc.any():
        key = gain * 10 ** 7 + dev
        if rng is None:
            g = int(np.argmax(key))
        else:
            k = min(top, int((key > 0).sum()))
            best = np.argpartition(-key, k - 1)[:k] if k < N else np.arange(N)
            best = sorted(best, key=lambda i: (-key[i], i))[:k]
            g = int(best[rng.randrange(len(best))])
        order.append(g)
        new = P.idx[g][unc[P.idx[g]]]
        unc[new] = False
        for u in new:
            gain[P.idx[u]] -= 1
            dev[P.idx[u]] -= P.n[u]
    return order


def prune(P, order, rng=None):
    """Step 2.2: drop AI cells whose cells all have another AI cell, in reverse order of choice (random order with rng)."""
    S = list(order)
    cnt = P.counts(S)
    seq = S[::-1]
    if rng is not None:
        seq = S[:]
        rng.shuffle(seq)
    for a in seq:
        if np.all(cnt[P.idx[a]] >= 2):
            S.remove(a)
            cnt[P.idx[a]] -= 1
    return S


def merge(P, S):
    """Step 2.3: two AI cells within 2H whose cells covered only by them all lie in the range of one cell become that cell."""
    S = list(S)
    done = False
    while not done:
        done = True
        cnt = P.counts(S)
        for i in range(len(S)):
            for j in range(i + 1, len(S)):
                a, b = S[i], S[j]
                if not np.any(P.M[a] & P.M[b]):            # farther apart than 2H
                    continue
                only = np.flatnonzero((P.M[a] | P.M[b]) & (cnt - P.M[a] - P.M[b] == 0))
                ok = np.all(P.M[only], axis=0) if len(only) else np.ones(len(P.cells), dtype=bool)
                ok[S] = False
                if ok.any():
                    g = int(np.flatnonzero(ok)[0])
                    S = [x for x in S if x not in (a, b)] + [g]
                    done = False
                    break
            if not done:
                break
    return S


def swap_chain(P, S0, rng, differ=2, steps=50):
    """Random cover-keeping swaps from S0 until the set differs from S0 by `differ` AI cells (None if stuck)."""
    S = list(S0)
    for _ in range(steps):
        cnt = P.counts(S)
        a = S[rng.randrange(len(S))]
        only = np.flatnonzero(P.M[a] & (cnt == 1))
        ok = np.all(P.M[only], axis=0) if len(only) else np.ones(len(P.cells), dtype=bool)
        ok[S] = False
        cand = np.flatnonzero(ok)
        if not len(cand):
            continue
        S = [x for x in S if x != a] + [int(cand[rng.randrange(len(cand))])]
        if len(set(S) - set(S0)) >= differ:
            return S
    return None


def diverse(P, sets, want, differ, rng, chains=200):
    """Step 2.5: keep in turn the sets differing from every kept set by `differ` AI cells or more; fill with swap chains."""
    kept = []
    for S in sets:
        if all(len(set(S) - set(K)) >= differ for K in kept):
            kept.append(sorted(S))
        if len(kept) >= want:
            return kept, 0
    made = 0
    for _ in range(chains):
        if len(kept) >= want or not kept:
            break
        S = swap_chain(P, kept[rng.randrange(len(kept))], rng, differ)
        if S is not None and all(len(set(S) - set(K)) >= differ for K in kept):
            kept.append(sorted(S))
            made += 1
    return kept, made


def disjoint_bound(P, adj, H):
    """Step 2.6: cells pairwise more than 2H apart, the farthest first; their number is a lower bound."""
    inside = set(P.cells)

    def far_from(srcs):
        d, todo = {s: 0 for s in srcs}, collections.deque(srcs)
        while todo:
            h = todo.popleft()
            for g in adj[h]:
                if g in inside and g not in d:
                    d[g] = d[h] + 1
                    todo.append(g)
        return d
    d0 = far_from([P.cells[0]])
    first = max(P.cells, key=lambda c: (d0[c], c))
    taken, dmin = [first], far_from([first])
    while True:
        c = max(P.cells, key=lambda c: (dmin[c], c))
        if dmin[c] <= 2 * H:
            break
        taken.append(c)
        dn = far_from([c])
        dmin = {g: min(dmin[g], dn[g]) for g in P.cells}
    return taken


def heuristic_covers(P, adj, H, a, rng):
    """Step 2, heuristic version, on one piece."""
    t0 = time.time()
    first = merge(P, prune(P, greedy(P)))
    found = [first]
    for _ in range(a.tries):
        found.append(merge(P, prune(P, greedy(P, rng), rng)))
    k = min(len(S) for S in found)
    seen, smallest = set(), []
    for S in found:
        f = frozenset(S)
        if len(S) == k and f not in seen:
            seen.add(f)
            smallest.append(sorted(S))
    kept, made = diverse(P, smallest, a.covers, a.differ, rng)
    lb = disjoint_bound(P, adj, H)
    return kept, dict(source="heuristic", k=k, first=len(first), distinct_smallest=len(smallest), from_chains=made,
                      lower_bound=len(lb), bound_cells=[list(c) for c in lb],
                      sizes={str(q): v for q, v in sorted(collections.Counter(len(S) for S in found).items())},
                      seconds=round(time.time() - t0, 2))


def solve(P, extra=(), limit=60.0, nodes=None):
    """MILP of the cover with every variable costing 1 and extra linear constraints (rows, lo, hi)."""
    N = len(P.cells)
    cons = [LinearConstraint(csr_matrix(P.M.astype(float)), lb=1, ub=np.inf)]
    for row, lo, hi in extra:
        cons.append(LinearConstraint(np.array([row], dtype=float), lb=lo, ub=hi))
    opts = dict(time_limit=limit * (10 if nodes else 1))   # with a node limit, the time limit is only a safety net
    if nodes:
        opts["node_limit"] = nodes
    r = milp(np.ones(N), constraints=cons, integrality=np.ones(N), bounds=Bounds(0, 1), options=opts)
    S = sorted(int(i) for i in np.flatnonzero(r.x > 0.5)) if r.x is not None else None
    return S, int(r.status)


def solver_covers(P, adj, H, a, rng):
    """Step 2, solver version, on one piece."""
    t0 = time.time()
    heur = sorted(merge(P, prune(P, greedy(P))))
    N = len(P.cells)
    lp = linprog(np.ones(N), A_ub=-csr_matrix(P.M.astype(float)), b_ub=-np.ones(N), bounds=[(0, 1)] * N, method="highs")
    lb = int(math.ceil(lp.fun - 1e-6))
    info = dict(heuristic=len(heur), lp=round(float(lp.fun), 3), lower_bound=lb)
    if lb == len(heur):
        best, info["source"] = heur, "heuristic, optimal by the LP bound"
    else:
        S, st = solve(P, [(np.ones(N), 0, len(heur) - 1)], a.limit_first, a.nodes)
        info["milp_status"] = st
        if st == 0 and S is not None:
            best, info["source"] = S, "MILP optimal"
        elif st == 2 or (st == 0 and S is None):
            best, info["source"] = heur, "heuristic, optimal (MILP infeasible)"
        elif S is not None:
            best, info["source"] = (S if len(S) < len(heur) else heur), "MILP at its limit"
        else:
            best, info["source"] = heur, "heuristic (MILP gave nothing)"
    k = len(best)
    covers, cuts, stop = [best], [], "enough"
    while len(covers) < a.covers:
        row = np.zeros(N)
        row[covers[-1]] = 1
        cuts.append((row, 0, k - a.differ))
        S, st = solve(P, [(np.ones(N), k, k)] + cuts, a.limit_next, a.nodes)
        if st == 2:
            stop = "no other cover of this size"
            break
        if S is None:
            stop = f"limit (status {st})"
            break
        covers.append(S)
    made = 0
    if len(covers) < a.covers and stop.startswith("limit"):
        covers, made = diverse(P, covers, a.covers, a.differ, rng)
    info.update(k=k, covers=len(covers), stop=stop, from_chains=made, seconds=round(time.time() - t0, 2))
    return covers, info


class Judge:
    """True score of a set of AI cells (algorithms 2 and 3), cached."""

    def __init__(self, C, m, cells, adj, n, info, R, H, rho, fcam):
        self.C, self.m, self.cells, self.adj, self.n, self.info, self.R, self.H = C, m, cells, adj, n, info, R, H
        self.unit = fcam * rho / 3600 * SIZE / PKT / 1000          # kJ a year per joule-at-unit-rate
        _, _, members = tables(C, m)
        self.where = {j: c for c, js in members.items() for j in js}
        self.ball = balls(cells, adj, H)
        self.cache, self.calls = {}, 0

    def lost(self, A):
        A = set(A)
        only = collections.Counter()
        for c in self.cells:
            mine = [a for a in self.ball[c] if a in A]
            if len(mine) == 1:
                only[mine[0]] += 1
        v = [only[a] for a in A]
        return max(v), round(sum(v) / len(v), 2)

    def __call__(self, A):
        key = frozenset(A)
        if key not in self.cache:
            self.calls += 1
            A = sorted(A)
            x = assign(self.cells, self.adj, self.n, A, self.H, self.R, rounds=4, C=self.C, m=self.m, info=self.info)[0]
            J = joules(*cost(self.C, self.m, A, x, self.adj, self.info, self.R)[:3])
            hot = max(J, key=lambda j: (J[j], -j))
            cell = self.where[hot]
            lmax, lmean = self.lost(A)
            self.cache[key] = dict(peak=J[hot] * self.unit, hot=hot, hot_cell=cell, hot_ai=x[cell], x=x,
                                   total=sum(J.values()) * self.unit, lost_max=lmax, lost_mean=lmean)
        return self.cache[key]

    def rank(self, A):
        s = self(A)
        return (round(s["peak"], 2), s["lost_max"], round(s["total"], 1))

    def branch(self, A):
        s = self(A)
        return cost(self.C, self.m, sorted(A), s["x"], self.adj, self.info, self.R, trace=s["hot"])[5]


def keeps_cover(ball_of, cells, A, old, new):
    B = (set(A) - {old}) | {new}
    return all(any(b in ball_of[c] for b in B) for c in cells)


def choose(C, m, a):
    summ, info, cells, adj, cand, _ = load(C, m)
    n = {c: int(info[c]["nodes"]) for c in cells}
    T = {}
    t0 = time.time()
    ball = balls(cells, adj, a.H)
    parts = pieces(cells, adj)
    T["1"] = round(time.time() - t0, 2)
    rng = random.Random(a.seed)
    per_piece, covers_by_piece = [], []
    t0 = time.time()
    for p in parts:
        P = Piece(p, ball, n)
        covs, inf = (heuristic_covers if a.version == "heuristic" else solver_covers)(P, adj, a.H, a, rng)
        if a.version == "solver":
            lb = disjoint_bound(P, adj, a.H)
            inf.update(disjoint_bound=len(lb), bound_cells=[list(c) for c in lb])
        covers_by_piece.append([[P.cells[i] for i in S] for S in covs])
        per_piece.append(dict(cells=len(p), **inf))
    K = max(len(cv) for cv in covers_by_piece)
    covers = [sorted(h for cv in covers_by_piece for h in (cv[k] if k < len(cv) else cv[0])) for k in range(K)]
    T["2"] = round(time.time() - t0, 2)
    judge = Judge(C, m, cells, adj, n, info, summ["R"], a.H, a.rho, a.fcam)
    t0 = time.time()
    scored = [(judge.rank(S), k, S) for k, S in enumerate(covers)]
    if a.with_old:
        old = sorted((int(r["q"]), int(r["r"])) for r in csv.DictReader(open(a.with_old)))
        scored.append((judge.rank(old), -1, old))
    _, kbest, A = min(scored)
    T["3"] = round(time.time() - t0, 2)
    trail = [dict(step=3, ai=len(A), peak=round(judge(A)["peak"], 3), cover=kbest,
                  peaks=[round(judge(S)["peak"], 3) for S in covers], lost=[judge(S)["lost_max"] for S in covers])]

    def swaps(A, rows):
        t = time.time()
        for rnd in range(a.rounds):
            s = judge(A)
            h = s["hot_ai"]
            near = {h: 0}
            todo = collections.deque([h])
            while todo:
                u = todo.popleft()
                if near[u] < 2:
                    for g in adj[u]:
                        if g not in near:
                            near[g] = near[u] + 1
                            todo.append(g)
            cand = [g for g in sorted(near) if g not in A and keeps_cover(ball, cells, A, h, g)]
            if not cand:
                break
            best = min(cand, key=lambda g: judge.rank((set(A) - {h}) | {g}))
            B = sorted((set(A) - {h}) | {best})
            rows.append(dict(step=4, round=rnd + 1, hot_ai=list(h), candidates=[list(g) for g in cand], best=list(best),
                             peak_before=round(s["peak"], 3), peak_best=round(judge(B)["peak"], 3),
                             kept=judge(B)["peak"] < s["peak"] - 1e-9, before=[list(c) for c in A]))
            if judge(B)["peak"] < s["peak"] - 1e-9:
                A = B
            else:
                break
        T["4"] = round(T.get("4", 0) + time.time() - t, 2)
        return A
    A = swaps(A, trail)
    table = [row_of(judge, A, "minimum")]
    best_seen = A
    reason = "budget met"
    added = 0
    while judge(A)["peak"] > a.budget:
        if added >= a.extra:
            reason = "added the most AI cells allowed, budget not met"
            break
        t = time.time()
        br = judge.branch(A)["carried"]
        cand = [c for c, f in sorted(br.items(), key=lambda kv: (-kv[1], kv[0])) if c not in A][:a.add_candidates]
        if not cand:
            reason = "no candidate in the hot branch"
            break
        g = min(cand, key=lambda c: judge.rank(set(A) | {c}))
        before = judge(A)["peak"]
        A = sorted(set(A) | {g})
        added += 1
        trail.append(dict(step=6, added=list(g), candidates=[list(c) for c in cand], branch=len(br),
                          flow={f"{c[0]},{c[1]}": round(f, 1) for c, f in br.items()}, peak_before=round(before, 3),
                          peak_after=round(judge(A)["peak"], 3), lowered=judge(A)["peak"] < before - 1e-9,
                          before=[list(c) for c in sorted(set(A) - {g})], hot_before=judge(sorted(set(A) - {g}))["hot"]))
        T["6"] = round(T.get("6", 0) + time.time() - t, 2)
        A = swaps(A, trail)
        table.append(row_of(judge, A, "added"))
        if judge.rank(A) < judge.rank(best_seen):
            best_seen = A
    if reason != "budget met":
        A = best_seen
    s = judge(A)
    return dict(A=A, covers=covers, per_piece=per_piece, table=table, trail=trail, reason=reason, times=T, judge_calls=judge.calls,
                peak=round(s["peak"], 3), hot_ai=list(s["hot_ai"]), lost_max=s["lost_max"], lost_mean=s["lost_mean"]), judge


def row_of(judge, A, what):
    s = judge(A)
    return dict(ai=len(A), what=what, peak=round(s["peak"], 3), hot_ai=list(s["hot_ai"]), hot_node=s["hot"],
                lost_max=s["lost_max"], lost_mean=s["lost_mean"], cells=[list(c) for c in sorted(A)])


def args(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cells_dir"); ap.add_argument("map"); ap.add_argument("out")
    ap.add_argument("--version", default="heuristic", choices=("heuristic", "solver"))
    ap.add_argument("--H", type=int, default=5)
    ap.add_argument("--budget", type=float, default=10.0, help="kJ a year of the hottest node (pending, P0-DEV 9.10)")
    ap.add_argument("--extra", type=int, default=4, help="AI cells added at most (pending, P0-DEV 9.10)")
    ap.add_argument("--covers", type=int, default=8)
    ap.add_argument("--differ", type=int, default=2)
    ap.add_argument("--rounds", type=int, default=3, help="rounds of swaps around the hot AI cell")
    ap.add_argument("--add-candidates", type=int, default=8)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--tries", type=int, default=200)
    ap.add_argument("--limit-first", type=float, default=300.0)
    ap.add_argument("--limit-next", type=float, default=60.0)
    ap.add_argument("--nodes", type=int, default=5000, help="node limit of every MILP, so a run gives the same sets on a busy machine "
                    "(P0-DEV 9.10: node limit in experiments); the time limits then become 10 times longer safety nets; 0: time limits only")
    ap.add_argument("--rho", type=float, default=5.0)
    ap.add_argument("--fcam", type=float, default=0.3)
    ap.add_argument("--with-old", default="", help="also score the AI cells of this file (q, r) in step 3")
    return ap.parse_args(argv)


def main():
    a = args()
    C, m = a.cells_dir.rstrip("/"), a.map
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    res, _ = choose(C, m, a)
    ch = {(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{C}/{m}-ch.csv"))}
    with open(f"{a.out}/{m}-aicells3-{a.version}.csv", "w") as f:
        f.write("q,r,ch\n" + "".join(f"{c[0]},{c[1]},{int(c in ch)}\n" for c in res["A"]))
    out = dict(map=m, version=a.version, H=a.H, budget=a.budget, extra=a.extra, seed=a.seed, scipy=scipy.__version__,
               ai=len(res["A"]), ai_on_ch=sum(c in ch for c in res["A"]), **{k: v for k, v in res.items() if k not in ("A", "covers")},
               covers=[[list(c) for c in S] for S in res["covers"]], seconds=round(time.time() - t0, 1))
    json.dump(out, open(f"{a.out}/{m}-aicells3-{a.version}.json", "w"), indent=1)
    print(json.dumps({k: out[k] for k in ("map", "version", "ai", "peak", "reason", "judge_calls", "seconds", "times")}))
    print(json.dumps(out["per_piece"]))
    for r in out["table"]:
        print(json.dumps({k: v for k, v in r.items() if k != "cells"}))


if __name__ == "__main__":
    main()
