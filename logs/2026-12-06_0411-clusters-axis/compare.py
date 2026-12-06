"""Clusters by the network axis (p0_axis.py, REVIEW 4.9-4.10) against the distributed CH choice (p0_ch.py, chatlog 467), seed 1.

    python3 compare.py CELLS_DIR MAP_DIR OUT.json

For each map and method: number of clusters, sizes, clusters in more than one piece on the CGW pairs, area over convex hull, visits
of the estimated tour (step 5 of p0_axis.py) to each cluster (runs of its cells along the productive order; 0: the tour never
crosses it), and the LoRa chain through CHs only: hops of every CH to the BS on the graph of the CHs and the BS (ranges of step 1),
the CHs left without a chain within the hop limit, and the largest relay load (cells) on the BFS tree of that graph. For the axis
clusters the chain chosen by the algorithm is also given.
"""
import collections, csv, json, math, os, sys

import numpy as np
from scipy.spatial import ConvexHull

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../../paper/j1/analysis")]
import p0_axis as P  # noqa: E402

MAPS = [f"pl-{s}-{d}-disc" for s in ("kego", "algonquin", "bausau") for d in (100, 200, 400, 816)]


def hull_ratio(cells, R):
    a1 = 1.5 * math.sqrt(3) * R ** 2
    pts = np.array([(x + R * math.cos(math.radians(30 + 60 * t)), y + R * math.sin(math.radians(30 + 60 * t)))
                    for h in cells for x, y in [P.centre(h, R)] for t in range(6)])
    return len(cells) * a1 / ConvexHull(pts).volume


def measure(c, own, chs):
    """own: cell -> cluster id; chs: cluster id -> CH node."""
    groups = collections.defaultdict(list)
    for h, k in own.items():
        groups[k].append(h)
    sizes = [len(v) for v in groups.values()]
    pieces = sum(not P.one_piece(c, v) for v in groups.values())
    hulls = [hull_ratio(v, c.R) for v in groups.values()]
    seq = [own[h] for h in c.order if h in own]
    runs = collections.Counter(k for k, prev in zip(seq, [None] + seq[:-1]) if k != prev)
    visits = [runs.get(k, 0) for k in groups]
    # LoRa graph of the CHs and the BS
    ids = sorted(chs)
    xy = np.array([c.nodes[chs[k]][:2] for k in ids] + [c.bs])
    rng = np.array([(c.a.range_high if chs[k] in c.high else c.a.range_ground) for k in ids] + [c.a.range_high]) * 1000
    d = np.linalg.norm(xy[:, None] - xy[None], axis=2)
    link = (d <= np.minimum(rng[:, None], rng[None])) & ~np.eye(len(xy), dtype=bool)
    hops = np.full(len(xy), -1)
    hops[-1] = 0
    par = {}
    front = [len(xy) - 1]
    while front:
        nxt = []
        for u in front:
            for v in np.flatnonzero(link[u] & (hops < 0)):
                hops[v] = hops[u] + 1
                par[v] = u
                nxt.append(v)
        front = nxt
    h = hops[:-1]
    load = {k: len(groups[ids[k]]) for k in range(len(ids))}
    for k in sorted(range(len(ids)), key=lambda k: -h[k]):
        if h[k] > 1:
            load[par[k]] += load[k]
    ok = (h > 0) & (h <= c.a.max_hops)
    return dict(K=len(groups), size_min=min(sizes), size_max=max(sizes), size_cv=round(float(np.std(sizes) / np.mean(sizes)), 3),
                pieces=pieces, hull_min=round(min(hulls), 3), hull_mean=round(float(np.mean(hulls)), 3),
                hollow=sum(x < c.a.hull for x in hulls), no_visit=sum(v == 0 for v in visits),
                visits_mean=round(float(np.mean(visits)), 2), visits_max=max(visits), ch_high=sum(chs[k] in c.high for k in ids),
                ch_to_bs=int((h == 1).sum()), ch_hops_max=int(h[ok].max()) if ok.any() else -1, ch_no_chain=int((~ok).sum()),
                relay_max=max(load[k] for k in range(len(ids)) if ok[k]) if ok.any() else -1)


def main():
    cd, md, out = sys.argv[1], sys.argv[2], sys.argv[3]
    res = {}
    for m in MAPS:
        a = P.args([cd, md, "/dev/null", "--map", m])
        c = P.run(cd, md, m, a)
        axis = measure(c, c.cluster_of, {k: o["ch"] for k, o in enumerate(c.clusters)})
        axis.update(chain_hops_max=max(o["hops"] for o in c.clusters), chain_to_bs=sum(o["parent"] == "BS" for o in c.clusters),
                    chain_load_max=max(o["load"] for o in c.clusters), violation=c.steps[10]["violation_after"],
                    tour_km=c.steps[5]["flight_km"])
        own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{cd}/{m}-clusters.csv"))}
        own = {h: k for h, k in own.items() if h in c.proj and k > 0}
        chs = {int(r["cluster"]): int(r["node"]) for r in csv.DictReader(open(f"{cd}/{m}-ch.csv"))}
        dist = measure(c, own, chs)
        res[m] = dict(axis=axis, dist=dist)
        print(m, "axis", axis)
        print(m, "dist", dist, flush=True)
    json.dump(res, open(out, "w"), indent=1)


if __name__ == "__main__":
    main()
