"""Chatlog 468: layer 2 of phase 0, the three algorithms (p0_aicells.py, p0_aiassign.py, p0_aicost.py) against the AI cells of
p0_ai.py --cells (exact cover, then swaps for the busiest medium; chatlog 464) on the 12 near-even maps, channel seeds 1-5,
H = 5, cells and clusters of chatlog 467. For both sets of AI cells (old, new) and three assignments: the
devices into the busiest AI cell, device-weighted hops, cells exactly H hops away, regions not in one piece, and the cost of
the cooperation at rho = 5 (busiest medium, hottest relay, AI node, per year). Assignments: nearest (straight routes as p0_ai.py,
and even routes), balanced (steps 1-3 of p0_aiassign.py), cost (steps 1-4, 4 rounds); even routes unless said. Robustness of each set: cells pushed beyond H by the loss of the worst CGW pair or the worst AI node.
Usage: python3 compare.py FOREST OUT.json"""
import collections, csv, json, math, sys, time
from multiprocessing import Pool

import numpy as np

sys.path[:0] = ["/home/user/wsn-uav/paper/j1/analysis"]
from p0_aicells import balls, bound, choose  # noqa: E402
from p0_aiassign import assign, regions_split  # noqa: E402
from p0_aicost import cost, joules  # noqa: E402
from p0_ch import load  # noqa: E402
from p0_energy import E_RX, E_RX_FAIL, E_TX, PKT, SIZE, TAU, YEAR  # noqa: E402

F, OUT = sys.argv[1:3]
H, RHO, FCAM = 5, 5.0, 0.3
MAPS = [f"pl-{s}-{r}-disc" for r in (816, 400, 200, 100) for s in ("kego", "algonquin", "bausau")]
UNIT = FCAM * RHO / 3600 * SIZE / PKT


def multi(adj, src, cells):
    d, todo = {s: 0 for s in src}, collections.deque(sorted(src))
    while todo:
        h = todo.popleft()
        for g in adj[h]:
            if g in cells and g not in d:
                d[g] = d[h] + 1
                todo.append(g)
    return d


def robust(cells, adj, A):
    cs = set(cells)
    worst_e = 0
    for h in cells:
        for g in list(adj[h]):
            if h < g:
                adj[h].remove(g); adj[g].remove(h)
                d = multi(adj, A, cs)
                worst_e = max(worst_e, sum(d.get(c, math.inf) > H for c in cells))
                adj[h].append(g); adj[g].append(h); adj[h].sort(); adj[g].sort()
    worst_a = max(sum(multi(adj, [b for b in A if b != a], cs).get(c, math.inf) > H for c in cells) for a in A)
    return worst_e, worst_a


def run(task):
    seed, m = task
    C = f"{F}/c467ch-s{seed}"
    summ, info, cells, adj, cand, _ = load(C, m)
    R, n = summ["R"], {c: int(info[c]["nodes"]) for c in cells}
    N = sum(n.values())
    old = sorted((int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{F}/ai468-s{seed}/ai-{m}-global-H{H}.csv")))
    t0 = time.time()
    def judge(A):   # step 5 of p0_aicells.py
        x = assign(cells, adj, n, A, H, R, rounds=4, C=C, m=m, info=info)[0]
        return max(joules(*cost(C, m, A, x, adj, info, R)[:3]).values())
    new, s1 = choose(cells, adj, n, H, judge=judge)
    t1 = time.time() - t0
    ball = balls(cells, adj, H)
    ch = {(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{C}/{m}-ch.csv"))}
    out = []
    for name, A in (("old", old), ("new", new)):
        we, wa = robust(cells, adj, A)
        base = dict(seed=seed, map=m, set=name, ai=len(A), devices=N, mean_load=N / len(A), bound=round(bound(A, cells, n, ball), 2),
                    worst_cgw_loss=we, worst_ai_loss=wa, ai_on_ch=sum(a in ch for a in A), choose_s=round(t1, 1) if name == "new" else None)
        for mode, rounds, rules in (("nearest", 0, ("straight", "even")), ("balanced", 0, ("even",)), ("cost", 4, ("even",))):
            t0 = time.time()
            x, hops, s2 = assign(cells, adj, n, A, H, R, nearest=mode == "nearest", rounds=rounds, C=C, m=m, info=info)
            t2 = time.time() - t0
            load_ = collections.Counter()
            for c, a in x.items():
                load_[a] += n[c]
            for rule in rules:
                tx, rx, rxf, medium, _ = cost(C, m, A, x, adj, info, R, rule)
                J = {j: (tx[j] * E_TX + rx[j] * E_RX + rxf[j] * E_RX_FAIL) * UNIT * YEAR for j in set(tx) | set(rx)}
                ai_nodes = {int(info[a]["cl"]) for a in A}
                relay = max(v for j, v in J.items() if j not in ai_nodes)
                aimax = max(J[j] for j in ai_nodes)
                out.append(dict(base, assign=mode, routes=rule, assign_s=round(t2, 2), assigned=len(x), max_load=max(load_.values()),
                                ratio=max(load_.values()) / (N / len(A)), hops_mean=sum(n[c] * h for c, h in hops.items()) / N,
                                hops_max=max(hops.values()), at_H=sum(h == H for h in hops.values()), split=regions_split(x, adj),
                                attempts_per_frame=sum(tx.values()) / N, busy_max=max(medium.values()) * UNIT * TAU,
                                relay_max_J=relay, ai_max_J=aimax, peak_J=max(relay, aimax), kept_round=s2.get("kept_round"),
                                relay_p99_J=float(np.percentile([v for j, v in J.items() if j not in ai_nodes], 99))))
    return out


if __name__ == "__main__":
    tasks = [(s, m) for s in range(1, 6) for m in MAPS]
    tasks.sort(key=lambda t: -int(t[1].split("-")[2]))   # big maps first
    rows = []
    with Pool(4) as pool:
        for r in pool.imap_unordered(run, tasks):
            rows += r
            print(r[0]["seed"], r[0]["map"], "new", r[-1]["ai"], "bound old/new", r[0]["bound"], r[-1]["bound"], flush=True)
    json.dump(rows, open(OUT, "w"), indent=0)
