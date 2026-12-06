"""Checks of step 2 of algorithm 1 (P0-DEV 9.10, p0_aicells3.py), both versions, on the case suite of P0-DEV 9.5 (hand-made graphs;
12 maps at H = 3, 5, 8; 10, 20, 30 % of the CGW pairs cut, 3 draws): every set is a cover of its piece; the sets of a version differ
pairwise by 2 AI cells or more; the solver gets the exact minimum (p0_aicells.cover, a separate MILP); LP and disjoint-cell bounds
are not above it; the heuristic is not below it; a second run gives the same sets.

    python3 cases2.py FOREST OUT.json
"""
import collections, json, os, random, sys, time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../../paper/j1/analysis"), os.path.join(HERE, "../2026-12-06_0138-p0-l2-ai")]
import p0_aicells3 as Q  # noqa: E402
from p0_aicells import balls, cover, pieces  # noqa: E402
from p0_ch import load  # noqa: E402

MAPS = [f"pl-{s}-{r}-disc" for r in (816, 400, 200, 100) for s in ("kego", "algonquin", "bausau")]
NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]


def lattice(cells, cut=()):
    cells = sorted(set(cells))
    cs, cut = set(cells), {frozenset(p) for p in cut}
    return cells, {h: sorted(g for d in NB for g in [(h[0] + d[0], h[1] + d[1])] if g in cs and frozenset((h, g)) not in cut)
                   for h in cells}


def disc(k):
    return [(q, r) for q in range(-k, k + 1) for r in range(-k, k + 1) if abs(q + r) <= k]


def unit_cases():
    out = []
    c, a = lattice([(0, 0)]); out.append(("one cell", c, a, 5))
    c, a = lattice([(q, 0) for q in range(40)]); out.append(("line of 40", c, a, 5))
    c, a = lattice(disc(6)); out.append(("disc of 127", c, a, 5))
    out.append(("disc of 127, H = 1", c, a, 1))
    out.append(("disc of 127, H = 20", c, a, 20))
    ring = [h for h in disc(9) if h not in disc(5)]
    c, a = lattice(ring); out.append(("ring around a lake", c, a, 5))
    two = disc(4) + [(q + 20, r) for q, r in disc(4)]
    c, a = lattice(two); out.append(("two pieces", c, a, 5))
    c, a = lattice(disc(6), cut=[((q, r), (q + 1, r)) for q, r in disc(6) if q == 0 and r != 0])
    out.append(("disc cut by a wall with one gap", c, a, 5))
    star = [(0, 0)] + [(k * d[0], k * d[1]) for d in NB for k in range(1, 12)]
    c, a = lattice(star); out.append(("star of six arms of 11", c, a, 5))
    return out


def step2(cells, adj, n, H, ver):
    a = Q.args(["x", "y", "/dev/null", "--version", ver, "--H", str(H)])
    rng = random.Random(1)
    ball = balls(cells, adj, H)
    out = []
    for p in pieces(cells, adj):
        P = Q.Piece(p, ball, n)
        covs, inf = (Q.heuristic_covers if ver == "heuristic" else Q.solver_covers)(P, adj, H, a, rng)
        out.append((P, covs, inf, len(Q.disjoint_bound(P, adj, H)), len(cover(p, ball, 300)[0])))
    return out


def check(name, cells, adj, H):
    n = {c: 20 for c in cells}
    r = dict(case=name, cells=len(cells), H=H, pieces=len(pieces(cells, adj)))
    t0 = time.time()
    fails = []
    for ver in ("heuristic", "solver"):
        res = step2(cells, adj, n, H, ver)
        again = step2(cells, adj, n, H, ver)
        k = sum(len(covs[0]) for _, covs, _, _, _ in res)
        exact = sum(e for *_, e in res)
        lbd = sum(b for _, _, _, b, _ in res)
        r[ver] = k
        r["exact"], r["disjoint_bound"] = exact, lbd
        for (P, covs, inf, b, e), (_, covs2, _, _, _) in zip(res, again):
            if not all(P.is_cover(S) for S in covs):
                fails.append(f"{ver}: not a cover")
            if any(len(set(x) - set(y)) < 2 for i, x in enumerate(covs) for y in covs[:i]):
                fails.append(f"{ver}: two sets differ by less than 2")
            if len({len(S) for S in covs}) != 1:
                fails.append(f"{ver}: sets of different sizes")
            if b > len(covs[0]):
                fails.append(f"{ver}: disjoint bound above the size")
            if ver == "solver" and inf["lower_bound"] > len(covs[0]):
                fails.append("solver: LP bound above the size")
            if [sorted(S) for S in covs] != [sorted(S) for S in covs2]:
                fails.append(f"{ver}: a second run differs")
        if ver == "solver" and k != exact:
            fails.append(f"solver {k} != exact {exact}")
        if ver == "heuristic" and k < exact:
            fails.append(f"heuristic {k} below exact {exact}")
    return dict(r, ok=not fails, fails=fails, seconds=round(time.time() - t0, 1))


def run(task):
    kind, name, m, H, extra = task
    if kind == "unit":
        c, a = extra
        return dict(map="unit", kind=kind, **check(name, c, a, H))
    summ, info, cells, adj, cand, _ = load(f"{F}/c467ch-s1", m)
    if kind == "cut":
        frac, s = extra
        rng = random.Random(100 * s + int(frac * 100))
        pairs = sorted({tuple(sorted((h, g))) for h in cells for g in adj[h]})
        keep = {p for p in pairs if rng.random() >= frac}
        adj = {h: [g for g in adj[h] if tuple(sorted((h, g))) in keep] for h in cells}
    return dict(map=m, kind=kind, **check(name, cells, adj, H))


F = sys.argv[1] if len(sys.argv) > 1 else ""

if __name__ == "__main__":
    OUT = sys.argv[2]
    tasks = [("unit", nm, None, H, (c, a)) for nm, c, a, H in unit_cases()]
    for m in MAPS:
        tasks += [("H", f"H = {H}", m, H, None) for H in (3, 5, 8)]
        tasks += [("cut", f"cut {f:g} draw {s}", m, 5, (f, s)) for f in (0.1, 0.2, 0.3) for s in (1, 2, 3)]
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
    print("heuristic above exact:", sum(r["heuristic"] > r["exact"] for r in rows), "of", len(rows))
    print("slowest:", max((r["seconds"], r["map"], r["case"]) for r in rows))
    for r in rows:
        if r["kind"] == "unit":
            print(r["case"], "exact", r["exact"], "heuristic", r["heuristic"], "solver", r["solver"], "disjoint", r["disjoint_bound"])
