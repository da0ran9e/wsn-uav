"""Distributed CH choice of phase 0 (chatlog 467): the cells, each through its CL and its CGW pairs, form clusters of about
--size cells and choose a CH in each, without the base station. A separate algorithm from cell building (p0_cells.py), whose
output it reads.

    python3 p0_ch.py CELLS_DIR MAP OUT_DIR [--size S] [--small 0.5] [--iters 0]

Every cell acts through its CL; a message to an adjacent cell goes over their CGW pair (one cell hop), a message between two
seeds over the border pair of their clusters nearest to both. A candidate cell holds a strong node that reaches every node of
the cell (p0_cells.py ch_pick >= 0). Steps:
  1 zones: a coarse hexagonal lattice of zone radius R x sqrt(size), so a whole zone holds about --size cells; every cell finds
    its zone from its own centre, as a node finds its cell, without messages;
  2 seeds: inside each zone the cells flood, over CGW pairs between cells of the zone, the candidate nearest the zone centre;
    a candidate starts its flood at the round given by its distance to the zone centre in cell spacings, unless it already
    holds a better one, and a cell forwards only what improves on what it holds. The winner becomes a seed; a zone in pieces
    gets a seed in every piece holding a candidate;
  3 clusters: one breadth-first wave from all seeds over CGW pairs; a cell joins the first offer (fewer hops, then the lower
    seed, then the lower sender) and so learns the cluster of each neighbour. Every cell sends its entry (id, CGW pairs and the
    clusters behind them, candidate flag) up the tree of the wave, merged on the way, so the seed holds its cluster's graph;
    every seed tells its size to the seeds of the clusters it touches;
  4 small clusters: in rounds, a cluster under --small x --size cells that touches another cluster, and is the smallest among
    the small clusters it touches, dissolves: its seed hands its cells to the touching clusters (nearest first, the smaller
    cluster on a tie) and sends their entries to the new seeds, which tell their new size around;
  5 balance: in rounds, every cluster X with a touching cluster Y smaller by two or more proposes to the smallest such Y up to
    (|X| - |Y|) // 2 border cells, which its seed picks one by one on the graph it holds (next to Y or to the cells already
    picked, not the seed, keeping the rest of X in one piece, most pairs into Y first, then the farthest from the seed). A
    cluster that proposes refuses proposals, the others accept the largest proposer, so the moves of a round touch disjoint
    clusters; the two seeds then tell their new sizes around. Until no cluster can propose (the sum of squared sizes falls at
    every move, so it ends);
  6 centre: each seed finds, on the graph it holds, the candidate cell with the least total hops to its cluster's cells (the
    seed itself on a tie). With --iters k, k times the seeds move there and steps 3-5 run again from the moved seeds (stopping
    when no seed moves or a set of seeds comes back); after the last round the clusters stay and the centre of each takes the CH;
  7 CH: the node the centre cell offers (p0_cells.py ch_pick: the CL if strong, else the strong node of the CL rule); the CL
    of that cell stays its CL.
Messages are counted per step in cell hops (a payload over one frame counts its frames) and turned into frames with the mean
ETX of a cell hop on the routing tables (CL to CGW, the CGW link, CGW to CL; a message only passing through a cell needs less).
Messages ride acknowledged unicast with retries, so they are not lost; the steps run in rounds of a common schedule.
Writes OUT_DIR/<map>-clusters.csv (q, r, cluster; 0 for a cell of a piece without candidate), <map>-ch.csv (per cluster),
<map>-ch.json (summary).
"""
import argparse, collections, csv, json, math, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
from p0_cells import cell_of  # noqa: E402

ENTRY = 16      # bytes of a cell's entry: id 2, mask of its CGW pairs 1, candidate flag and hops 1, the cluster behind each pair 2 x 6
PAYLOAD = 100   # bytes of an 802.15.4 frame left for a message


def centre(h, R):
    return (math.sqrt(3) * R * (h[0] + h[1] / 2), 1.5 * R * h[1])


def hops_from(src, cells, adj):
    d, todo = {src: 0}, collections.deque([src])
    while todo:
        h = todo.popleft()
        for g in adj[h]:
            if g in cells and g not in d:
                d[g] = d[h] + 1
                todo.append(g)
    return d


def connected(cells, adj):
    return not cells or len(hops_from(next(iter(cells)), cells, adj)) == len(cells)


def seeds_of(cells, adj, cand, R, size, cost):
    """Steps 1-2: the zone of every cell, then the seeds: inside each zone the best candidate (nearest the zone centre) is
    flooded over CGW pairs between cells of the zone; a candidate starts its flood at the round given by its distance to the
    zone centre in cell spacings, unless it already holds a better one, and a cell forwards only what improves on what it
    holds."""
    Rz = R * math.sqrt(size)
    zone = {h: cell_of(*centre(h, R), Rz) for h in cells}
    key = {h: (math.dist(centre(h, R), centre(zone[h], Rz)) / (math.sqrt(3) * R), h) for h in cand}
    start = sorted((math.ceil(key[h][0]), h) for h in cand)
    best, changed, t, i = {h: None for h in cells}, [], 0, 0
    while changed or i < len(start):
        while i < len(start) and start[i][0] <= t:
            h = start[i][1]
            i += 1
            if best[h] is None or key[h] < best[h]:
                best[h] = key[h]
                changed.append(h)
        inbox = collections.defaultdict(list)
        for h in changed:
            for g in adj[h]:
                if zone[g] == zone[h]:
                    cost["seed_msgs"] += 1
                    inbox[g].append(best[h])
        changed = sorted(g for g, o in inbox.items() if best[g] is None or min(o) < best[g])
        for g in changed:
            best[g] = min(inbox[g])
        t += 1
    cost["seed_rounds"] += t
    return sorted(h for h in cand if best[h] == key[h])


def spread(adj, own, allowed, prio):
    """The wave: offers go from the cells of own into the cells of allowed not yet in own; a cell joins the best offer (fewer
    hops, then the seed of lower priority number, then the lower sender). own: cell -> (seed, hops, parent), updated. Rounds."""
    front, rounds = sorted(h for h in own if any(g in allowed and g not in own for g in adj[h])), 0
    while front:
        rounds += 1
        offers = collections.defaultdict(list)
        for h in front:
            s, k, _ = own[h]
            for g in adj[h]:
                if g in allowed and g not in own:
                    offers[g].append((k + 1, prio[s], h, s))
        front = sorted(offers)
        for g in front:
            k, _, h, s = min(offers[g])
            own[g] = (s, k, h)
    return rounds


def gather_frames(own):
    """Frames to send every cell's entry up its tree to the seed, entries merged at each cell."""
    kids = collections.defaultdict(list)
    for h, (s, k, p) in own.items():
        if p is not None:
            kids[p].append(h)
    sub = {}
    for h in sorted(own, key=lambda h: -own[h][1]):
        sub[h] = 1 + sum(sub[c] for c in kids[h])
    return sum(math.ceil(ENTRY * sub[h] / PAYLOAD) for h in own if own[h][2] is not None)


def frames(n):
    return math.ceil(n * ENTRY / PAYLOAD)


class State:
    """Clusters during steps 3-5 as their seeds hold them: seed -> its cells (with their CGW pairs and, from the wave, the
    cluster of every neighbour), cell -> seed, hops of each cell to its seed inside its cluster, sizes of touching clusters."""

    def __init__(self, adj, members):
        self.adj, self.members = adj, members
        self.refresh()

    def refresh(self):
        self.where = {h: s for s, c in self.members.items() for h in c}
        self.depth, self.parent = {}, {}
        for s, c in self.members.items():
            d, todo = {s: 0}, collections.deque([s])
            while todo:
                h = todo.popleft()
                for g in self.adj[h]:
                    if g in c and g not in d:
                        d[g] = d[h] + 1
                        self.parent[g] = h
                        todo.append(g)
            self.depth.update(d)
        self.size = {s: len(c) for s, c in self.members.items()}
        self.touch = collections.defaultdict(set)
        for h, s in self.where.items():
            for g in self.adj[h]:
                if g in self.where and self.where[g] != s:
                    self.touch[s].add(self.where[g])

    def link(self, X, Y):
        """Cell hops of a message from the seed of X to the seed of Y over their nearest border pair."""
        return min(self.depth[h] + 1 + self.depth[g] for h in self.members[X] for g in self.adj[h] if self.where.get(g) == Y)

    def advert(self, X):
        """Messages for the seed of X to tell its size to the seeds of the clusters it touches."""
        return sum(self.link(X, Y) for Y in self.touch[X])

    def reach(self, cells):
        """Messages for a seed to reach the given cells of its cluster down its tree, merged on shared hops."""
        seen = set()
        for h in cells:
            while h in self.parent and h not in seen:
                seen.add(h)
                h = self.parent[h]
        return len(seen)


def batch(st, X, Y, b):
    """Up to b border cells X can give Y, picked one by one on the graph the seed of X holds: a cell next to Y or to the cells
    already picked, not the seed, whose loss keeps the rest of X in one piece; most pairs into what Y would hold first, then
    the farthest from the seed of X."""
    adj, rest, picked, into = st.adj, set(st.members[X]), [], set(st.members[Y])
    while len(picked) < b:
        opts = sorted((-sum(g in into for g in adj[h]), -st.depth[h], h) for h in rest
                      if h != X and any(g in into for g in adj[h]))
        h = next((h for *_, h in opts if connected(rest - {h}, adj)), None)
        if h is None:
            break
        picked.append(h)
        rest.discard(h)
        into.add(h)
    return picked


def grow(adj, seeds, size, small, cost, trace=None):
    """Steps 3-5 from the given seeds. Returns seed -> its cells; trace, a list, gets the clusters after each step."""
    prio = {s: i for i, s in enumerate(seeds)}
    own = {s: (s, 0, None) for s in seeds}
    cost["wave_rounds"] += spread(adj, own, set(adj), prio)
    cost["wave_msgs"] += sum(len(adj[h]) for h in own)   # a cell that joins offers over all its CGW pairs
    cost["gather_msgs"] += gather_frames(own)
    members = collections.defaultdict(set)
    for h, (s, k, p) in own.items():
        members[s].add(h)
    st = State(adj, members)
    snap = lambda name: trace.append((name, {s: set(c) for s, c in st.members.items()})) if trace is not None else None
    snap("wave")
    cost["advert_msgs"] += sum(st.advert(X) for X in st.members)
    while True:   # 4 small clusters
        lows = {s for s in st.members if st.size[s] < small * size and st.touch[s]}
        go = [s for s in sorted(lows) if all((st.size[s], s) < (st.size[t], t) for t in st.touch[s] if t in lows)]
        if not go:
            break
        cost["dissolve_rounds"] += 1
        cost["dissolved"] += len(go)
        grew = set()
        for s in go:   # the seed of s hands its cells to the touching clusters, nearest first, the smaller cluster on a tie
            cells, to = st.members[s], {}
            front = sorted(h for h in cells if any(st.where.get(g) not in (None, s) for g in adj[h]))
            for h in front:
                to[h] = min(((st.size[st.where[g]], st.where[g]) for g in adj[h] if st.where.get(g) not in (None, s)))[1]
            while len(to) < len(cells):
                nxt = {}
                for h in front:
                    for g in adj[h]:
                        if g in cells and g not in to:
                            nxt[g] = min(nxt.get(g, (math.inf, None)), (st.size[to[h]], to[h]))
                front = sorted(nxt)
                for g in front:
                    to[g] = nxt[g][1]
            gets = collections.Counter(to.values())
            cost["dissolve_msgs"] += (st.reach(cells) + sum(st.link(s, A) * frames(n) for A, n in gets.items())
                                      + sum(len(adj[h]) for h in cells))   # tell the cells, entries to the new seeds, neighbours
            grew |= set(gets)
            del st.members[s]
            for h, A in to.items():
                st.members[A].add(h)
        st.refresh()
        cost["advert_msgs"] += sum(st.advert(X) for X in grew)
    snap("small")
    while True:   # 5 balance
        props = {}
        for X in sorted(st.members):
            for Y in sorted(st.touch[X], key=lambda Y: (st.size[Y], Y)):
                if st.size[Y] > st.size[X] - 2:
                    break
                cells = batch(st, X, Y, (st.size[X] - st.size[Y]) // 2)
                if cells:
                    props[X] = (Y, cells)
                    break
        if not props:
            break
        cost["balance_rounds"] += 1
        acc = {}
        for X, (Y, cells) in sorted(props.items()):
            cost["balance_msgs"] += 2 * st.link(X, Y)   # proposal and answer
            if Y not in props and (Y not in acc or (-st.size[X], X) < (-st.size[acc[Y]], acc[Y])):
                acc[Y] = X
        for Y, X in sorted(acc.items()):
            cells = props[X][1]
            cost["balance_msgs"] += st.reach(cells) + st.link(X, Y) * frames(len(cells)) + sum(len(adj[h]) for h in cells)
            cost["moves"] += 1
            cost["moved_cells"] += len(cells)
            st.members[X] -= set(cells)
            st.members[Y] |= set(cells)
        st.refresh()
        cost["advert_msgs"] += sum(st.advert(X) + st.advert(Y) for Y, X in acc.items())
    snap("balance")
    return dict(st.members)


def medoid(s, cells, adj, cand):
    """The candidate cell of the cluster with the least total hops to its cells, the seed itself on a tie."""
    return min((h for h in cells if h in cand), key=lambda h: (sum(hops_from(h, cells, adj).values()), h != s, h))


def choose(cells, adj, cand, R, size, small=0.5, iters=0, trace=None):
    """Steps 1-6 on the cell graph adj (cells linked by CGW pairs) with candidate cells cand. Returns seed -> its cells, seed ->
    the centre cell of its cluster, and the message counts and rounds per step; trace, a list, gets the seeds and the clusters
    after each step."""
    cost = collections.Counter()
    seeds = seeds_of(cells, adj, cand, R, size, cost)
    cost["seeds"] = len(seeds)
    if trace is not None:
        trace.append(("seeds", list(seeds)))
    seen, members, centres = {tuple(seeds)}, {}, {}
    for it in range(iters + 1):
        members = grow(adj, seeds, size, small, cost, trace)
        centres = {s: medoid(s, members[s], adj, cand) for s in members}
        moved = {s: c for s, c in centres.items() if c != s}
        if it == iters or not moved or tuple(sorted(centres.values())) in seen:
            break
        cost["centre_msgs"] += sum(hops_from(s, members[s], adj)[c] for s, c in moved.items())   # the seed role moves
        seeds = sorted(centres.values())
        seen.add(tuple(seeds))
        cost["regrown"] += 1
    cost["centre_msgs"] += sum(hops_from(s, members[s], adj)[c] for s, c in centres.items())   # the CH role to the centre
    return members, centres, cost


def load(C, m):
    """Cells, CGW graph, candidates, cell rows and the mean frames of a cell hop from p0_cells.py outputs."""
    summ = json.load(open(f"{C}/{m}-cells.json"))
    info = {(int(r["q"]), int(r["r"])): r for r in csv.DictReader(open(f"{C}/{m}-cells.csv"))}
    cells = sorted(info)
    adj, gw = {h: [] for h in cells}, {}
    for r in csv.DictReader(open(f"{C}/{m}-cgw.csv")):
        a, b = (int(r["qA"]), int(r["rA"])), (int(r["qB"]), int(r["rB"]))
        adj[a].append(b); adj[b].append(a)
        gw[(a, b)], gw[(b, a)] = (int(r["gwA"]), 1 / float(r["quality"])), (int(r["gwB"]), 1 / float(r["quality"]))
    for h in adj:
        adj[h].sort()
    to_gw, to_cl = {}, {}
    for r in csv.DictReader(open(f"{C}/{m}-routes.csv")):
        if r["role"] == "CGW":
            to_gw[(int(r["node"]), (int(r["toward_q"]), int(r["toward_r"])))] = float(r["etx"])
        else:
            to_cl[int(r["node"])] = float(r["etx"])
    hop = [to_gw[(int(info[a]["cl"]), b)] + e + to_cl[gw[(b, a)][0]] for (a, b), (g, e) in gw.items()]
    cand = {h for h in cells if int(info[h]["ch_pick"]) >= 0}
    return summ, info, cells, adj, cand, float(np.mean(hop)) if hop else 0.0


def report(cells, adj, members, centres):
    """Sizes, hops to the centre, connectivity of a clustering (seed -> cells, seed -> centre)."""
    sizes = [len(c) for c in members.values()]
    d = {s: hops_from(centres[s], members[s], adj) for s in members}
    hops = [v for s in members for v in d[s].values()]
    return dict(clusters=len(members), size_min=min(sizes, default=0), size_max=max(sizes, default=0),
                size_cv=round(float(np.std(sizes) / np.mean(sizes)), 3) if sizes else 0.0,
                hops_mean=round(float(np.mean(hops)), 3) if hops else 0.0, radius_max=max(hops, default=0),
                unassigned=len(cells) - sum(sizes), connected=all(len(d[s]) == len(members[s]) for s in members))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cells_dir"); ap.add_argument("map"); ap.add_argument("out")
    ap.add_argument("--size", type=int, default=0, help="cells per cluster; 0: the cells of 2.08 km2 (80 cells of R = 100 m)")
    ap.add_argument("--small", type=float, default=0.5)
    ap.add_argument("--iters", type=int, default=0)
    A = ap.parse_args()
    C, m = A.cells_dir.rstrip("/"), A.map
    os.makedirs(A.out, exist_ok=True)
    summ0, info, cells, adj, cand, per_hop = load(C, m)
    R, N = summ0["R"], summ0["nodes"]
    size = A.size or int(2.08e6 / (1.5 * math.sqrt(3) * R * R))
    members, centres, cost = choose(cells, adj, cand, R, size, A.small, A.iters)
    order = sorted(members, key=lambda s: centres[s])
    cid = {s: i + 1 for i, s in enumerate(order)}
    where = {h: s for s, c in members.items() for h in c}
    with open(f"{A.out}/{m}-clusters.csv", "w") as f:
        f.write("q,r,cluster\n" + "".join(f"{h[0]},{h[1]},{cid[where[h]] if h in where else 0}\n" for h in cells))
    crow = []
    for s in order:
        c = centres[s]
        d = hops_from(c, members[s], adj)
        crow.append(dict(cluster=cid[s], q=c[0], r=c[1], node=int(info[c]["ch_pick"]), cl=int(info[c]["cl"]),
                         is_cl=int(info[c]["ch_pick"] == info[c]["cl"]), size=len(members[s]), radius=max(d.values()),
                         mean_hops=round(float(np.mean(list(d.values()))), 3)))
    with open(f"{A.out}/{m}-ch.csv", "w") as f:
        f.write("cluster,q,r,node,cl,is_cl,size,radius,mean_hops\n")
        f.writelines(",".join(str(v) for v in r.values()) + "\n" for r in crow)
    msgs = sum(v for k, v in cost.items() if k.endswith("_msgs"))
    summ = dict(map=m, R=R, cells=len(cells), nodes=N, size_target=size, small=A.small, iters_max=A.iters,
                candidates=len(cand), **report(cells, adj, members, centres), ch_is_cl=sum(r["is_cl"] for r in crow),
                cost=dict(cost), msgs_per_cell=round(msgs / len(cells), 1), frames_per_cell_hop=round(per_hop, 2),
                frames_per_node=round(msgs * per_hop / N, 2))
    json.dump(summ, open(f"{A.out}/{m}-ch.json", "w"), indent=1)
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
