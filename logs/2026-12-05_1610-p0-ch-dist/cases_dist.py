"""Chatlog 467 part 2: cases of the distributed CH choice (paper/j1/analysis/p0_ch.py, defaults) on the 12 near-even maps and on
hand-made cell graphs. Every run is checked for: it ends (20 s alarm, no error); every cell of a piece of the CGW graph holding a
candidate cell is in a cluster, no other cell is; every cluster in one piece; every piece holding a candidate has a cluster;
centres distinct, each a candidate cell inside its own cluster; no cluster under --small x --size cells touches another cluster;
no two touching clusters differ by two cells or more while the larger has a border cell it can give (the end of step 5).
Map cases: channel seeds 1-5; size x 0.5 and x 2; the strong share redrawn at 0.1, 1, 2, 10 % (3 draws); 10, 20, 30 % of the CGW
pairs cut at random (3 draws). Unit cases: listed in UNIT.
Usage: python3 cases_dist.py FOREST_DIR OUT.json"""
import collections, csv, json, math, random, signal, sys, time

sys.path[:0] = ["/home/user/wsn-uav/paper/j1/analysis"]
from p0_ch import State, batch, choose, connected, hops_from, load  # noqa: E402

F, OUT = sys.argv[1:3]
MAPS = [f"pl-{s}-{r}-disc" for r in (816, 400, 200, 100) for s in ("kego", "algonquin", "bausau")]
NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]


def alarm(*_):
    raise TimeoutError


signal.signal(signal.SIGALRM, alarm)


def pieces(cells, adj):
    left, out = set(cells), []
    while left:
        p = set(hops_from(next(iter(left)), left, adj))
        out.append(p)
        left -= p
    return out


def run(cells, adj, cand, R, size, small=0.5):
    r = dict(cells=len(cells), cand=len(cand), size=size, graph_pieces=len(pieces(cells, adj)))
    t0 = time.time()
    signal.alarm(20)
    try:
        members, centres, cost = choose(cells, adj, cand, R, size, small)
        signal.alarm(0)
    except TimeoutError:
        return dict(r, ok=False, error="timeout")
    except Exception as e:   # noqa: BLE001 (a case that breaks the algorithm is a result here)
        signal.alarm(0)
        return dict(r, ok=False, error=f"{type(e).__name__}: {e}"[:120])
    parts = pieces(cells, adj)
    piece = {h: i for i, p in enumerate(parts) for h in p}
    with_cand = {i for i, p in enumerate(parts) if p & cand}
    where = {h: s for s, c in members.items() for h in c}
    st = State(adj, {s: set(c) for s, c in members.items()})
    unbalanced = sum(1 for X in st.members for Y in st.touch[X] if st.size[X] >= st.size[Y] + 2 and batch(st, X, Y, 1))
    checks = dict(all_cells=set(where) == {h for i in with_cand for h in parts[i]},
                  connected=all(connected(c, adj) for c in members.values()),
                  per_piece=all(any(piece[s] == i for s in members) for i in with_cand),
                  centres=len(set(centres.values())) == len(members) and all(c in cand and c in members[s] for s, c in centres.items()),
                  no_small=all(st.size[s] >= small * size or not st.touch[s] for s in st.members),
                  balanced=unbalanced == 0)
    sizes = sorted(len(c) for c in members.values())
    return dict(r, ok=all(checks.values()), seconds=round(time.time() - t0, 2), clusters=len(members),
                sizes=[sizes[0], sizes[-1]] if sizes else [], left_out=len(cells) - len(where), rounds=sum(v for k, v in cost.items() if k.endswith("_rounds")),
                **{k: v for k, v in checks.items() if not v})


def lattice(cells, cut=()):
    cells = sorted(set(cells))
    cs, cut = set(cells), {frozenset(p) for p in cut}
    return cells, {h: sorted(g for d in NB for g in [(h[0] + d[0], h[1] + d[1])] if g in cs and frozenset((h, g)) not in cut) for h in cells}


def disc(n):
    return [(q, r) for q in range(-n, n + 1) for r in range(-n, n + 1) if abs(q + r) <= n]


UNIT = []
c, a = lattice([(0, 0)]); UNIT.append(("one cell, candidate", c, a, set(c), 9))
UNIT.append(("one cell, no candidate", c, a, set(), 9))
c, a = lattice([(q, 0) for q in range(40)]); UNIT.append(("line of 40, candidate at one end", c, a, {(0, 0)}, 9))
UNIT.append(("line of 40, all candidates", c, a, set(c), 9))
c, a = lattice(disc(6)); UNIT.append(("disc of 127, all candidates", c, a, set(c), 9))
UNIT.append(("disc of 127, one candidate on the rim", c, a, {(6, 0)}, 9))
UNIT.append(("disc of 127, no candidate", c, a, set(), 9))
ring = [h for h in disc(7) if h not in disc(4)]
c, a = lattice(ring); UNIT.append(("ring around a lake, candidates every 5th cell", c, a, set(c[::5]), 9))
two = [(q, r) for q, r in disc(4)] + [(q + 20, r) for q, r in disc(4)]
c, a = lattice(two); UNIT.append(("two pieces, candidates in one", c, a, {h for h in c if h[0] < 10}, 9))
c, a = lattice(disc(6), cut=[((q, r), (q + 1, r)) for q, r in disc(6) if q == 0]); UNIT.append(("disc cut by a wall with one gap", c, a, set(c[::3]), 9))
star = [(0, 0)] + [(k * d[0], k * d[1]) for d in NB for k in range(1, 12)]
c, a = lattice(star); UNIT.append(("star of six arms of 11", c, a, {(0, 0)}, 9))
UNIT.append(("star, candidates at the tips", c, a, {(11 * d[0], 11 * d[1]) for d in NB}, 9))
c, a = lattice(disc(6)); UNIT.append(("disc of 127, size 1", c, a, set(c), 1))
UNIT.append(("disc of 127, size 500", c, a, set(c[::7]), 500))

rows = []
for name, c, a, cand, size in UNIT:
    rows.append(dict(map="unit", kind="unit", case=name, **run(c, a, cand, 100.0, size)))
print("unit:", sum(r["ok"] for r in rows), "of", len(rows), "pass;", "; ".join(f"{r['case']} ({r.get('error') or ','.join(k for k in r if r[k] is False and k != 'ok')})" for r in rows if not r["ok"]))
for m in MAPS:
    base = None
    for seed in range(1, 6):
        summ, info, cells, adj, cand, ph = load(f"{F}/c467ch-s{seed}", m)
        R = summ["R"]
        size = int(2.08e6 / (1.5 * math.sqrt(3) * R * R))
        rows.append(dict(map=m, kind="seed", case=f"seed {seed}", **run(cells, adj, cand, R, size)))
        if seed == 1:
            base = (cells, adj, cand, R, size)
    cells, adj, cand0, R, size = base
    for f in (0.5, 2):
        rows.append(dict(map=m, kind="size", case=f"size x {f:g}", **run(cells, adj, cand0, R, max(1, round(size * f)))))
    nodes = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{F}/c467ch-s1/{m}-nodes.csv"))]
    for share in (0.001, 0.01, 0.02, 0.1):
        for s in (1, 2, 3):
            rng = random.Random(1000 * s + int(share * 1000))
            cand = {h for h in nodes if rng.random() < share}
            rows.append(dict(map=m, kind="strong", case=f"strong {share:g} draw {s}", **run(cells, adj, cand, R, size)))
    pairs = sorted({tuple(sorted((h, g))) for h in cells for g in adj[h]})
    for frac in (0.1, 0.2, 0.3):
        for s in (1, 2, 3):
            rng = random.Random(100 * s + int(frac * 100))
            keep = {p for p in pairs if rng.random() >= frac}
            a2 = {h: [g for g in adj[h] if tuple(sorted((h, g))) in keep] for h in cells}
            rows.append(dict(map=m, kind="cut", case=f"cut {frac:g} draw {s}", **run(cells, a2, cand0, R, size)))
    bad = [r for r in rows if r["map"] == m and not r["ok"]]
    print(f"{m}: {sum(r['map'] == m for r in rows)} runs, {len(bad)} failed: " +
          "; ".join(f"{r['case']} ({r.get('error') or ','.join(k for k in r if r[k] is False and k != 'ok')})" for r in bad[:6]), flush=True)
json.dump(rows, open(OUT, "w"), indent=0)
by = collections.defaultdict(lambda: [0, 0])
for r in rows:
    by[r["kind"]][0] += 1; by[r["kind"]][1] += r["ok"]
print({k: f"{v[1]}/{v[0]} pass" for k, v in by.items()})
