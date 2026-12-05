"""Chatlog 466: cases of the CH choice (uav-l2/tools/partition.py with candidates and cut) on the 12 near-even maps.
Every run is checked for: it ends (20 s alarm, no error); distinct medoids, one per cluster, min(K, candidate cells) clusters
when the CGW graph is in one piece and at least one in every piece holding a candidate cell; every cell of such a piece in a
cluster; every cluster in one piece over the CGW pairs; sizes within floor and ceil of cells / clusters of its piece; every
medoid on a candidate cell and inside its own cluster.
Cases: seeds of the first medoid; K halved and doubled; the strong share redrawn at 1, 2, 10 % and 0.1 % (fewer candidate
cells than K is possible); 10, 20, 30 % of the CGW pairs cut at random (the CGW graph may fall apart).
Usage: python3 cases_ch.py FOREST_DIR CELLS_SUBDIR OUT.json"""
import collections, csv, glob, json, math, random, signal, sys, time

sys.path[:0] = ["/home/user/wsn-uav/uav-l2/tools"]
from partition import partition  # noqa: E402

F, CS, OUT = sys.argv[1:4]
NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]


def alarm(*_):
    raise TimeoutError


signal.signal(signal.SIGALRM, alarm)


def pieces(cells, cut):
    left, out = set(cells), []
    while left:
        s0 = left.pop(); comp, st = {s0}, [s0]
        while st:
            h = st.pop()
            for d in NB:
                g = (h[0] + d[0], h[1] + d[1])
                if g in left and (h, g) not in cut:
                    left.discard(g); comp.add(g); st.append(g)
        out.append(comp)
    return out


def run(land, cut, cand, K, seed):
    """One run of the CH choice and its checks."""
    n = len(land)
    r = dict(K=K, cand=len(cand), graph_pieces=len(pieces(land, cut)))
    t0 = time.time()
    signal.alarm(20)
    try:
        owner, med, it, over = partition(land, math.ceil(n / K), random.Random(seed), cand=cand, k=K, cut=cut)
        signal.alarm(0)
    except TimeoutError:
        return dict(r, ok=False, error="timeout")
    except Exception as e:   # noqa: BLE001 (a case that breaks the algorithm is a result here)
        signal.alarm(0)
        return dict(r, ok=False, error=f"{type(e).__name__}: {e}"[:120])
    parts = pieces(land, cut)
    piece = {h: i for i, p in enumerate(parts) for h in p}
    with_cand = [i for i, p in enumerate(parts) if set(p) & cand]
    per = collections.Counter(piece[m] for m in med)   # clusters in each piece
    sizes = collections.Counter(owner.values())
    split = sum(len(pieces([h for h in owner if owner[h] == i], cut)) > 1 for i in sizes)
    floor_ceil = all(len(parts[piece[med[i]]]) // per[piece[med[i]]] <= sizes[i] <= -(-len(parts[piece[med[i]]]) // per[piece[med[i]]])
                     for i in sizes)
    expect_k = min(K, len(cand)) if len(parts) == 1 else None
    checks = dict(k_clusters=len(set(med)) == len(med) == len(sizes) and (expect_k is None or len(med) == expect_k)
                  and all(per[i] >= 1 for i in with_cand),
                  all_cells=set(owner) == {h for i in with_cand for h in parts[i]}, connected=split == 0,
                  sizes_floor_ceil=floor_ceil, medoid_cand=all(m in cand for m in med),
                  medoid_inside=all(owner.get(m) == i for i, m in enumerate(med)))
    return dict(r, ok=all(checks.values()), rounds=it, seconds=round(time.time() - t0, 2), split=split, clusters=len(med),
                sizes=[min(sizes.values()), max(sizes.values())] if sizes else [], left_out=len(land) - len(owner),
                **{k: v for k, v in checks.items() if not v})


rows = []
for W in sorted(glob.glob(f"{F}/pl-*-disc")):
    m = W.rstrip("/").split("/")[-1]
    land = {(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
    nodes = [((int(r["q"]), int(r["r"])), float(r["cap"])) for f in glob.glob(f"{W}/c*-nodesin.csv") for r in csv.DictReader(open(f))]
    nodes.sort()
    linked = {((int(r["qA"]), int(r["rA"])), (int(r["qB"]), int(r["rB"]))) for r in csv.DictReader(open(f"{F}/{CS}/{m}-cgw.csv"))}
    pairs = sorted({tuple(sorted((h, (h[0] + d[0], h[1] + d[1])))) for h in land for d in NB if (h[0] + d[0], h[1] + d[1]) in land})
    cut0 = frozenset(x for a, b in pairs if (a, b) not in linked for x in ((a, b), (b, a)))
    cand0 = {h for h, c in nodes if c > 0.5}
    K0 = json.load(open(f"{W}/map.json"))["clusters"]
    cases = [("seed", f"seed {s}", cut0, cand0, K0, s) for s in range(1, 11)]
    cases += [("K", f"K x {f}", cut0, cand0, max(1, round(K0 * f)), 1) for f in (0.5, 2)]
    for share in (0.001, 0.01, 0.02, 0.1):
        for s in (1, 2, 3):
            rng = random.Random(1000 * s + int(share * 1000))
            cand = {h for h, _ in nodes if rng.random() < share}
            cases.append(("strong", f"strong {share:g} draw {s}", cut0, cand, K0, s))
    for frac in (0.1, 0.2, 0.3):
        for s in (1, 2, 3):
            rng = random.Random(100 * s + int(frac * 100))
            keep = [p for p in sorted(linked) if rng.random() >= frac]
            cut = frozenset(x for a, b in pairs if (a, b) not in set(keep) for x in ((a, b), (b, a)))
            cases.append(("cut", f"cut {frac:g} draw {s}", cut, cand0, K0, s))
    for kind, name, cut, cand, K, seed in cases:
        rows.append(dict(map=m, kind=kind, case=name, **run(land, cut, cand, K, seed)))
    bad = [r for r in rows if r["map"] == m and not r["ok"]]
    print(f"{m}: {sum(r['map'] == m for r in rows)} runs, {len(bad)} failed: " +
          "; ".join(f"{r['case']} ({r.get('error') or ','.join(k for k in r if r[k] is False and k != 'ok')})" for r in bad[:6]))
json.dump(rows, open(OUT, "w"), indent=0)
by = collections.defaultdict(lambda: [0, 0])
for r in rows:
    by[r["kind"]][0] += 1; by[r["kind"]][1] += r["ok"]
print({k: f"{v[1]}/{v[0]} pass" for k, v in by.items()})
