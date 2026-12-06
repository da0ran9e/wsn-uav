"""Layer 2 of phase 0, algorithm 1, improved trial (chatlog 481, P0-DEV 9.7 and 9.8): choose the AI cells. Same inputs and
outputs as p0_aicells.py, which stays as it is for comparison.

    python3 p0_aicells2.py CELLS_DIR MAP OUT_DIR [--H 5] [--budget 10] [--rho 5] [--extra 3] [--kicks 12] [--judge 4]

Changes against p0_aicells.py (letters of P0-DEV 9.7):
  a  the number of AI cells is no longer frozen at the set-cover minimum: for k = minimum, minimum + 1, ..., minimum + --extra
     the best set of k AI cells is searched, judged on the true cost (algorithms 2 and 3), and the first k whose hottest node
     spends at most --budget kJ a year on the record flow at --rho is kept; the table of all k is written either way;
  b  the stand-in score of the swaps is the entrance load instead of the balance bound: every cell goes to its nearest AI cell,
     the devices of a region enter its AI cell evenly over the CGW pairs that face the region, and inside the AI cell the flow
     follows the routing table of p0_cells.py to the AI node (the CL); the score is the joules of the hottest node of any AI
     cell. It is the part of algorithm 3 where the hottest node sits, and costs a few milliseconds;
  d  diversity by kicks instead of MILP restarts: after the swap search converges, --kicks times one random cover-keeping swap
     is forced and the swap search runs again; all distinct local optima are kept, the --judge best by the score go to the
     true cost;
  f  the redundancy is reported: for every AI cell, the cells that lose every AI cell within H if it fails.
Not done here: c (two AI cells swapped at once) and e (choosing which node of an AI cell becomes the AI node: the routing
tables of p0_cells.py only hold routes toward the CL and the CGWs, so another AI node needs a layer-1 change).
Writes OUT_DIR/<map>-aicells.csv (q, r, ch) and <map>-aicells.json (summary with the table by k).
"""
import argparse, collections, csv, json, os, random, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
from p0_aicells import balls, cover, pieces  # noqa: E402
from p0_aicost import cost, joules, tables  # noqa: E402
from p0_ch import load  # noqa: E402
from p0_energy import E_RX, E_RX_FAIL, E_TX, PKT, SIZE, YEAR  # noqa: E402


def nearest(A, cells, adj):
    """cell -> nearest AI cell by cell hops (multi-source BFS, ties to the AI cell reached first in sorted order)."""
    own, todo = {a: a for a in A}, collections.deque(sorted(A))
    while todo:
        h = todo.popleft()
        for g in adj[h]:
            if g not in own:
                own[g] = own[h]
                todo.append(g)
    return own


class Entrance:
    """Change b: joules of the hottest node inside the AI cells when every region enters its AI cell evenly over its CGW pairs."""

    def __init__(self, C, m, info, n, cells, adj):
        self.route, self.gw, self.members = tables(C, m)
        self.info, self.n, self.cells, self.adj = info, n, cells, adj

    def walk(self, s, t, f, tx, rx, rxf):
        while s != t:
            nxt, e = self.route[(s, t)]
            e1 = max(e - (self.route[(nxt, t)][1] if nxt != t else 0.0), 1.0)
            tx[s] += f * e1; rx[nxt] += f; rxf[nxt] += f * (e1 - 1)
            s = nxt

    def score(self, A):
        own = nearest(A, self.cells, self.adj)
        load = collections.Counter()
        for c, a in own.items():
            load[a] += self.n[c]
        worst = 0.0
        for a in A:
            tx, rx, rxf = collections.Counter(), collections.Counter(), collections.Counter()
            t = int(self.info[a]["cl"])
            for j in self.members[a]:
                self.walk(j, t, 1.0, tx, rx, rxf)
            ent = [self.gw[(a, b)][0] for b in self.adj[a] if own.get(b) == a and (a, b) in self.gw]
            out = load[a] - self.n[a]
            for g in ent:
                rx[g] += out / len(ent)
                self.walk(g, t, out / len(ent), tx, rx, rxf)
            J = joules(tx, rx, rxf)
            worst = max([worst] + list(J.values()))
        return worst


def lost_if_fails(A, cells, ball):
    """Change f: for every AI cell, the number of cells with no other AI cell within H."""
    Aset = set(A)
    cnt = collections.Counter()
    for c in cells:
        near = [a for a in ball[c] if a in Aset]
        if len(near) == 1:
            cnt[near[0]] += 1
    return max(cnt.values()) if cnt else 0, sum(cnt.values()) / len(A)


def swap_search(A, cells, ball, score, rng=None, force=False):
    """Cover-keeping swaps of one AI cell, each AI cell in turn takes its best swap by score, until a round finds none. With
    force, one random cover-keeping swap is made first (a kick)."""
    A = sorted(A)

    def options(rest):
        need = [c for c in cells if not any(b in ball[c] for b in rest)]
        if not need:
            return set(cells) - set(rest)
        o = set(ball[need[0]])
        for c in need[1:]:
            o &= set(ball[c])
        return o - set(rest)

    if force:
        for a in rng.sample(A, len(A)):
            rest = [b for b in A if b != a]
            o = sorted(options(rest) - {a})
            if o:
                A = sorted(rest + [rng.choice(o)])
                break
    best = score(A)
    changed = True
    while changed:
        changed = False
        for a in list(A):
            if a not in A:
                continue
            rest = [b for b in A if b != a]
            top = None
            for b in sorted(options(rest) - {a}):
                s = score(rest + [b])
                if s < best - 1e-9 and (top is None or s < top[0]):
                    top = (s, b)
            if top:
                best, A = top[0], sorted(rest + [top[1]])
                changed = True
    return A, best


def grow(A, cells, score):
    """Change a: add the one cell that lowers the score most."""
    return min(((score(sorted(A + [c])), c) for c in cells if c not in A))[1]


def choose(C, m, cells, adj, n, info, R, H, budget_kj, rho, extra, kicks, n_judge, seed=1):
    from p0_aiassign import assign   # algorithm 2 judges with its cost rounds, algorithm 3 counts
    ball, parts = balls(cells, adj, H), pieces(cells, adj)
    unit = 0.3 * rho / 3600 * SIZE / PKT
    ent = Entrance(C, m, info, n, cells, adj)
    score = ent.score
    A0 = []
    for p in parts:
        s, _ = cover(p, ball, 300.0)
        A0 += s
    kmin, rng, table, base = len(A0), random.Random(seed), [], A0
    for k in range(kmin, kmin + extra + 1):
        if k > kmin:
            base = sorted(base + [grow(base, cells, score)])
        A, sc = swap_search(base, cells, ball, score)
        found = {tuple(A): sc}
        cur = A
        for _ in range(kicks):
            B, sb = swap_search(cur, cells, ball, score, rng, force=True)
            found.setdefault(tuple(B), sb)
            if sb <= found[tuple(cur)]:
                cur = B
        cands = sorted(found.items(), key=lambda kv: kv[1])[:n_judge]
        judged = []
        for A_, sc_ in cands:
            x = assign(cells, adj, n, list(A_), H, R, rounds=4, C=C, m=m, info=info)[0]
            peak = max(joules(*cost(C, m, list(A_), x, adj, info, R)[:3]).values()) * unit / 1000
            judged.append((peak, sc_ * unit / 1000, list(A_)))
        peak, sc_, A_ = min(judged)
        lmax, lmean = lost_if_fails(A_, cells, ball)
        table.append(dict(k=k, peak_kJ=round(peak, 2), entrance_kJ=round(sc_, 2), distinct_sets=len(found), judged=len(judged),
                          lost_max=lmax, lost_mean=round(lmean, 1), cells=A_))
        base = A_
        if peak <= budget_kj:
            break
    keep = next((t for t in table if t["peak_kJ"] <= budget_kj), min(table, key=lambda t: t["peak_kJ"]))
    return keep, table, kmin


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cells_dir"); ap.add_argument("map"); ap.add_argument("out")
    ap.add_argument("--H", type=int, default=5)
    ap.add_argument("--budget", type=float, default=10.0, help="kJ a year the hottest node may spend on the record flow")
    ap.add_argument("--rho", type=float, default=5.0, help="people per hour per camera")
    ap.add_argument("--extra", type=int, default=3, help="most AI cells added above the set-cover minimum")
    ap.add_argument("--kicks", type=int, default=12)
    ap.add_argument("--judge", type=int, default=4, help="sets per k judged on the true cost")
    a_ = ap.parse_args()
    C, m = a_.cells_dir.rstrip("/"), a_.map
    os.makedirs(a_.out, exist_ok=True)
    summ, info, cells, adj, cand, _ = load(C, m)
    n = {c: int(info[c]["nodes"]) for c in cells}
    t0 = time.time()
    keep, table, kmin = choose(C, m, cells, adj, n, info, summ["R"], a_.H, a_.budget, a_.rho, a_.extra, a_.kicks, a_.judge)
    ch = {(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{C}/{m}-ch.csv"))}
    A = keep["cells"]
    with open(f"{a_.out}/{m}-aicells.csv", "w") as f:
        f.write("q,r,ch\n" + "".join(f"{a[0]},{a[1]},{int(tuple(a) in ch)}\n" for a in A))
    out = dict(map=m, H=a_.H, budget_kJ=a_.budget, rho=a_.rho, kmin=kmin, ai=len(A), met=keep["peak_kJ"] <= a_.budget,
               table=[{k: v for k, v in t.items() if k != "cells"} for t in table], seconds=round(time.time() - t0, 1))
    json.dump(out, open(f"{a_.out}/{m}-aicells.json", "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
