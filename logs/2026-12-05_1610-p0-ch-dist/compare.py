"""Chatlog 467 part 2: the distributed CH choice (paper/j1/analysis/p0_ch.py) against the centralized one (uav-l2/tools/partition.py
with candidates and cut, chatlog 466) on the 12 near-even maps, channel seeds 1-5 (cells from p0_cells.py with ch_pick).
The centralized run gets the K the distributed run found, so both are compared at the same number of clusters; also run with
K = ceil(cells / size). Variants of the distributed run: --iters 0 (default), 1, 3 and --small 0.3, 0.5 (default), 0.7.
Usage: python3 compare.py FOREST_DIR OUT.json"""
import collections, json, math, random, sys, time

sys.path[:0] = ["/home/user/wsn-uav/paper/j1/analysis", "/home/user/wsn-uav/uav-l2/tools"]
from p0_ch import choose, load, report  # noqa: E402
from partition import partition  # noqa: E402

F, OUT = sys.argv[1:3]
MAPS = [f"pl-{s}-{r}-disc" for r in (816, 400, 200, 100) for s in ("kego", "algonquin", "bausau")]
NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
rows = []
for seed in range(1, 6):
    C = f"{F}/c467ch-s{seed}"
    for m in MAPS:
        summ, info, cells, adj, cand, per_hop = load(C, m)
        R, N = summ["R"], summ["nodes"]
        size = int(2.08e6 / (1.5 * math.sqrt(3) * R * R))
        land = set(cells)
        cut = frozenset((h, g) for h in cells for d in NB for g in [(h[0] + d[0], h[1] + d[1])] if g in land and g not in adj[h])
        base = dict(seed=seed, map=m, cells=len(cells), nodes=N, size=size, candidates=len(cand), per_hop=round(per_hop, 3))
        for iters in (0, 1, 3):
            for small in (0.3, 0.5, 0.7):
                if iters != 0 and small != 0.5:
                    continue
                t0 = time.time()
                members, centres, cost = choose(cells, adj, cand, R, size, small, iters)
                msgs = sum(v for k, v in cost.items() if k.endswith("_msgs"))
                rows.append(dict(base, algo="dist", iters=iters, small=small, **report(cells, adj, members, centres),
                                 msgs_per_cell=round(msgs / len(cells), 2), frames_per_node=round(msgs * per_hop / N, 3),
                                 cost=dict(cost), seconds=round(time.time() - t0, 2)))
                if iters == 0 and small == 0.5:
                    K = len(members)
        for k in sorted({K, math.ceil(len(cells) / size)}):
            t0 = time.time()
            owner, med, it, over = partition(land, math.ceil(len(cells) / k), random.Random(seed), cand=cand, k=k, cut=cut)
            mem = collections.defaultdict(set)
            for h, i in owner.items():
                mem[i].add(h)
            rows.append(dict(base, algo="central", k_from="dist" if k == K else "size", **report(cells, adj, mem, dict(enumerate(med))),
                             seconds=round(time.time() - t0, 2)))
    print(seed, "done", flush=True)
json.dump(rows, open(OUT, "w"), indent=0)
