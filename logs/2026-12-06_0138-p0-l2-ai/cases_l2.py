"""Chatlog 473: cases of the three layer-2 algorithms (p0_aicells.py, p0_aiassign.py, p0_aicost.py). Every run is checked for: it
ends (alarm, no error); algorithm 1: every cell within H hops of an AI cell of its own piece of the CGW graph, as few AI cells as
the exact set cover; algorithm 2: every cell assigned to an AI cell within H, every AI cell to itself, every region in one piece,
the busiest AI cell at or above the balance bound; with costs: the kept assignment's hottest node no hotter than step 3's, and
algorithm 3 delivers every record (frames received by the AI nodes = devices - AI cells, at one frame per device).
Map cases (seed 1, 12 maps): H = 3, 5, 8 with the whole pipeline; 10, 20, 30 % of the CGW pairs cut at random (3 draws) with the
whole pipeline; devices of 5 % of the cells times 10 (3 draws), algorithms 1-2 without costs. Unit cases (hand-made graphs,
algorithms 1-2 without costs): listed in UNIT. Usage: python3 cases_l2.py FOREST OUT.json"""
import collections, json, math, random, signal, sys, time
from multiprocessing import Pool

import numpy as np

sys.path[:0] = ["/home/user/wsn-uav/paper/j1/analysis"]
from p0_aicells import balls, bound, choose, cover, pieces  # noqa: E402
from p0_aiassign import assign, regions_split  # noqa: E402
from p0_aicost import cost, joules  # noqa: E402
from p0_ch import load  # noqa: E402

F, OUT = sys.argv[1:3]
MAPS = [f"pl-{s}-{r}-disc" for r in (816, 400, 200, 100) for s in ("kego", "algonquin", "bausau")]
NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]


def alarm(*_):
    raise TimeoutError


def check(cells, adj, n, H, R, full=None, limit=600):
    """Algorithms 1-2 (and 3 when full = (C, m, info)), then the checks."""
    r = dict(cells=len(cells), devices=sum(n.values()), H=H, graph_pieces=len(pieces(cells, adj)))
    signal.signal(signal.SIGALRM, alarm)
    signal.alarm(limit)
    t0 = time.time()
    try:
        judge = None
        if full:
            C, m, info = full

            def judge(A):
                x = assign(cells, adj, n, A, H, R, rounds=4, C=C, m=m, info=info)[0]
                return max(joules(*cost(C, m, A, x, adj, info, R)[:3]).values())
        A, s1 = choose(cells, adj, n, H, starts=4, judge=judge)   # 4 starts: the checks are on correctness
        x, hops, s2 = assign(cells, adj, n, A, H, R, rounds=4 if full else 0, **(dict(C=C, m=m, info=info) if full else {}))
        if full:
            tx, rx, rxf, medium, _ = cost(C, m, A, x, adj, info, R)
            ai_nodes = {int(info[a]["cl"]) for a in A}
            delivered = sum(rx[j] for j in ai_nodes)
        signal.alarm(0)
    except TimeoutError:
        return dict(r, ok=False, error="timeout")
    except Exception as e:   # noqa: BLE001 (a case that breaks an algorithm is a result here)
        signal.alarm(0)
        return dict(r, ok=False, error=f"{type(e).__name__}: {e}"[:160])
    ball = balls(cells, adj, H)
    fewest = sum(len(cover(p, ball, 300)[0]) for p in pieces(cells, adj))
    load_ = collections.Counter()
    for c, a in x.items():
        load_[a] += n[c]
    piece = {c: i for i, p in enumerate(pieces(cells, adj)) for c in p}
    checks = dict(covered=all(any(a in ball[c] and piece[a] == piece[c] for a in A) for c in cells), fewest=len(A) == fewest,
                  assigned=set(x) == set(cells) and all(h <= H for h in hops.values()), own=all(x[a] == a for a in A),
                  regions=regions_split(x, adj) == 0, above_bound=max(load_.values()) >= bound(A, cells, n, ball) - 1e-6)
    if full:
        checks["kept_not_worse"] = s2["hottest_by_round"][s2["kept_round"]] <= 1 + 1e-9
        checks["delivered"] = abs(delivered - (sum(n.values()) - len(A))) < 1e-6 * sum(n.values())
    return dict(r, ok=all(checks.values()), seconds=round(time.time() - t0, 1), ai=len(A), fewest_cover=fewest,
                max_load=max(load_.values()), mean_load=round(sum(n.values()) / len(A), 1), **{k: v for k, v in checks.items() if not v})


def lattice(cells, cut=()):
    cells = sorted(set(cells))
    cs, cut = set(cells), {frozenset(p) for p in cut}
    return cells, {h: sorted(g for d in NB for g in [(h[0] + d[0], h[1] + d[1])] if g in cs and frozenset((h, g)) not in cut) for h in cells}


def disc(k):
    return [(q, r) for q in range(-k, k + 1) for r in range(-k, k + 1) if abs(q + r) <= k]


def unit_cases():
    out = []
    c, a = lattice([(0, 0)]); out.append(("one cell", c, a, {h: 20 for h in c}, 5))
    c, a = lattice([(q, 0) for q in range(40)]); out.append(("line of 40", c, a, {h: 20 for h in c}, 5))
    c, a = lattice(disc(6)); out.append(("disc of 127", c, a, {h: 20 for h in c}, 5))
    out.append(("disc of 127, H = 1", c, a, {h: 20 for h in c}, 1))
    out.append(("disc of 127, H = 20", c, a, {h: 20 for h in c}, 20))
    out.append(("disc of 127, one cell with 2000 devices", c, a, {h: (2000 if h == (3, 0) else 20) for h in c}, 5))
    ring = [h for h in disc(9) if h not in disc(5)]
    c, a = lattice(ring); out.append(("ring around a lake", c, a, {h: 20 for h in c}, 5))
    two = disc(4) + [(q + 20, r) for q, r in disc(4)]
    c, a = lattice(two); out.append(("two pieces", c, a, {h: 20 for h in c}, 5))
    c, a = lattice(disc(6), cut=[((q, r), (q + 1, r)) for q, r in disc(6) if q == 0 and r != 0]); out.append(("disc cut by a wall with one gap", c, a, {h: 20 for h in c}, 5))
    star = [(0, 0)] + [(k * d[0], k * d[1]) for d in NB for k in range(1, 12)]
    c, a = lattice(star); out.append(("star of six arms of 11", c, a, {h: 20 for h in c}, 5))
    return out


def run(task):
    kind, name, m, H, extra = task
    if kind == "unit":
        c, a, n, H = extra
        return dict(map="unit", kind=kind, case=name, **check(c, a, n, H, 100.0))
    C = f"{F}/c467ch-s1"
    summ, info, cells, adj, cand, _ = load(C, m)
    R, n = summ["R"], {c: int(info[c]["nodes"]) for c in cells}
    if kind == "cut":
        frac, s = extra
        rng = random.Random(100 * s + int(frac * 100))
        pairs = sorted({tuple(sorted((h, g))) for h in cells for g in adj[h]})
        keep = {p for p in pairs if rng.random() >= frac}
        adj = {h: [g for g in adj[h] if tuple(sorted((h, g))) in keep] for h in cells}
    if kind == "skew":
        rng = random.Random(7 * extra)
        for c in rng.sample(cells, max(1, len(cells) // 20)):
            n[c] *= 10
        return dict(map=m, kind=kind, case=name, **check(cells, adj, n, H, R))
    return dict(map=m, kind=kind, case=name, **check(cells, adj, n, H, R, (C, m, info)))


if __name__ == "__main__":
    tasks = [("unit", nm, None, None, (c, a, n, H)) for nm, c, a, n, H in unit_cases()]
    for m in MAPS:
        tasks += [("H", f"H = {H}", m, H, None) for H in (3, 5, 8)]
        tasks += [("cut", f"cut {f:g} draw {s}", m, 5, (f, s)) for f in (0.1, 0.2, 0.3) for s in (1, 2, 3)]
        tasks += [("skew", f"skew draw {s}", m, 5, s) for s in (1, 2, 3)]
    tasks.sort(key=lambda t: -int(t[2].split("-")[2]) if t[2] else 0)
    rows = []
    with Pool(4) as pool:
        for r in pool.imap_unordered(run, tasks):
            rows.append(r)
            if not r["ok"]:
                print("FAILED", r, flush=True)
    json.dump(rows, open(OUT, "w"), indent=0)
    by = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        by[r["kind"]][0] += 1; by[r["kind"]][1] += r["ok"]
    print({k: f"{v[1]}/{v[0]} pass" for k, v in by.items()})
    print("slowest:", max((r.get("seconds", 0), r["map"], r["case"]) for r in rows))
    for r in rows:
        if r["kind"] == "unit":
            print(r["case"], "| AI", r.get("ai"), "fewest", r.get("fewest_cover"), "max/mean load", r.get("max_load"), r.get("mean_load"), "s", r.get("seconds"))
