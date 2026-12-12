"""Centralized clustering and CH choice by a network axis, a trial of REVIEW mục 4.9 (chatlog 477-478, 480). The BS runs it once the
cells and CGW pairs of layer 1 are built (p0_cells.py), on what it knows: the field deployment data (positions, capability, which nodes
have LoRa), the cell graph of CGW pairs, its own position and the UAV figures. It has no landmark map.

    python3 p0_axis.py CELLS_DIR MAP_DIR OUT_DIR [--seed 1] [parameters below]

Steps (each returns its intermediate results, kept in a dict for the step figures of fig_axis_1206.py):
  1 LoRa candidates and LoRa graph: the strong nodes (they carry LoRa, chatlog 460) are the CH candidates; a share of them stands high
    (assumed, no measurement yet) and hears farther; two LoRa nodes, or a node and the BS (high antenna), are linked when their distance
    is within the range of the weaker one; hops to the BS by BFS; candidates beyond the hop limit are dropped;
  2 empty area and depth: a cell is networked when it has nodes and at least one CGW pair; every other lattice cell is empty; enclosed
    empty patches smaller than --void cells count as networked; the depth of a cell is its lattice hop count to the nearest empty cell;
  3 middle axis: the cells whose depth is a local maximum along one of the three lattice directions (not below either opposite
    neighbour and above at least one) are anchors; the whole networked area is thinned, shallow cells first: a cell that is not an
    anchor goes when its remaining neighbours form one run around it and it has an empty side, so the area never splits or gets a
    new hole (distance-ordered thinning, as in image processing); the result is a connected line network through the anchors, with a
    ring around each enclosed hole; corner cells go too, so the lines are one cell wide. Then spurs are pruned, in rounds: a dead-end
    branch goes when it is shorter than --min-len, lies in a strip narrower than --min-width (the two rules of REVIEW 4.9), or is no
    longer than the depth of the junction it hangs from (added: it stays inside the largest disc around the junction, so it is only a
    bump of the edge).
  4 trunk: from the axis cell nearest the BS the farthest axis end A, from A the farthest end B (hops along the axis); the trunk is
    the cheapest axis path A-B where a cell costs 1 + --deep x (1 - its depth / the largest depth), so among paths of about the same
    length the deeper one wins; the end nearer the BS starts the tour; the other axis cells form branches, each hanging from the
    trunk cells next to it (two or more for a ring around a hole). Then the lateral offset of every networked cell, its CGW hops to
    the nearest axis cell, is checked against --relay-hops plus the cell spacings within --cov (the A2G coverage): while some cells
    are beyond, a lane is added in the largest piece of them (the double sweep again, on the CGW pairs inside the piece) and joined
    to the axis by the shortest CGW path from the lane.
  5 estimated tour: the productive order walks the trunk from its start; at every trunk cell it first goes through the branches
    hanging there (a depth-first walk over the non-trunk axis cells, never stepping back onto the trunk, which keeps rings whole),
    then moves on along the trunk. Between two cells of the order that are not adjacent the UAV takes the shortest path over the
    networked area (a transit leg): back along the branch, or across to the next part when that is shorter. The order of the
    children at every fork is chosen by trying all permutations, fork after fork, while the total length falls. Every productive
    piece and every transit leg is then simplified (Douglas-Peucker, tolerance the larger of 0.6 R and half the turn radius) and its
    corners rounded with arcs of --turn radius, or smaller where two corners are too close (tight corners); a reversal over 150
    degrees, inside a piece or where two pieces meet, is a turn-around, counted with an extra pi x --turn of flight;
  6 projection: every networked cell takes the axis cell nearest in CGW hops (BFS from all axis cells, ties to the earlier one on the
    tour); its tour position is that cell's place in the productive order, its lateral offset the hops.
  7 cut and CH: a dynamic program over the cuts of the productive order, from the end of the tour back to its start. A segment of
    consecutive tour positions is a cluster holding the cells projected onto it. Its cost: --w-shape x (how much shorter than
    --min-len along the tour + how much narrower than --min-width, the width being the cluster area over its length + cells beyond
    the lateral offset), --w-void x (empty cells inside the convex hull of its cell centres, per cell), --w-split x (CGW pieces
    beyond one), --w-bal x (relative distance of its cell count from --size, squared), --w-mid x (km from the CH to the middle of
    the segment), --w-hop x (LoRa hops of the CH to the BS); a cut where the tour jumps (transit), narrows (depth below its neighbours) or turns 90 degrees or more earns
    --bonus. The state at a cut is the CH of the cluster that starts there and the size of its LoRa run (the CHs that send through
    it); the CH of the next cluster sends either to this CH (they must hear each other, the run stays within --max-hops) or
    straight to the BS (it must hear the BS); the first cluster's CH hears the BS. The load of a CH, its cells plus those of the
    clusters sending through it, must fit the cells a CH reports in one window (--lora-bytes over --cell-bytes). Candidates of a
    segment are, to keep the program fast, the 8 ground and the 8 high LoRa nodes nearest its middle by tour position.
  8 connectivity and balance: a cluster in more than one piece on the CGW pairs keeps the piece with its CH; every other piece
    joins the touching cluster it has most CGW pairs with. A cluster over --over x --size pushes cells along the nearest chain of
    touching clusters to one with room, all or nothing: on every link the border cell with most CGW pairs into the next cluster,
    whose loss keeps the giver in one piece, which is not the CH's cell and which stays within the lateral offset of the taker's
    own axis cells (balance, Y7, must not break the shape, Y4). Loads along the LoRa chain are counted again;
  9 final CH: a cluster changed by step 8 takes the LoRa node nearest the middle of its tour segment among those that still hear its
    parent (the CH it sends to, or the BS) and the CHs that send to it; ties go to a high node, then to the higher capability;
  10 shape and local repair: per cluster the length along the tour, the mean width (area over length), the largest lateral offset
    (CGW hops to its own axis cells), the ratio of its area to its convex hull, the load and LoRa hops of its CH. The violation of
    a cluster sums how far it is shorter, narrower, below --hull in that ratio, and its cells beyond the lateral offset; up to
    --repair rounds, each violating cluster takes the single border move (giving a cell to a touching cluster or taking one) that
    most lowers the total violation, keeping both clusters in one piece, the CH cells, the sizes within [--under, --over] x --size
    and the loads within the LoRa capacity. What is left is reported.
With --route smooth (chatlog 513, REVIEW mục 4.13) steps 4-5 come from p0_smooth.py: the same passes, drawn on the land boundary
smoothed on a fine raster, so the assumed flight path follows no detail smaller than about a cell.
With --route parallel (chatlog 514-517, REVIEW mục 4.14) steps 4-5 come from p0_smooth.py too: one main axis on the smoothed area, a
main pass pushed to one side where the area is wide, and passes of the way back in bands parallel to the other edge, at a wished
distance from the edge that falls on the way back to --edge-min x --cov; passes shorter than --min-pass x the flight of one cluster
are dropped (chatlog 518); cells still beyond the lateral offset bend the nearest pass (--bend).
With --route passes (chatlog 512, REVIEW mục 4.12) steps 4-5 are replaced: the axis is an estimate of the flight path, so a trunk
with branches and lanes flown out and back is replaced by passes along the edge of the networked area:
  4p wide pieces are the pieces of depth --relay-hops + cells of --cov + 1 or more that go at least one cell deeper; around each the
    pass region holds the cells down to the depth of its outer ring, which lies --slack cells nearer the edge than the deepest ring
    still reaching the edge (for the teeth of the edge), but no nearer than one ring reaching the middle allows; a piece too deep
    for one ring gets inner rings, each reaching the ring outside it and the last the middle. The region is these pieces with the
    middle axis of step 3; axis cells at a dead end whose cells are all reached by other route cells are peeled. The closed walk
    along the edge of the region (Moore-neighbour tracing on the lattice) flies along one side of a wide piece and back along the
    other side (the main axis pushed to one side, a parallel secondary axis on the other), and out and back along an axis line
    where the area is narrow; a ring around an enclosed hole and the inner rings join it at the two cells nearest each other when
    they reach cells it does not; cells still beyond the lateral offset get out-and-back lanes as in step 4;
  5p the walk is started where the whole flight, with the straight legs from the BS to the start and from the end back to the BS,
    is shortest (every start and both directions are tried); the productive order keeps the first visit of every cell, a cell met
    again lies on a transit leg, the flight ends at the last new cell; smoothing as in step 5.
Writes OUT_DIR/<map>-axis.json (summary per step), <map>-axis-clusters.csv (q, r, cluster from 1 in tour order) and
<map>-axis-ch.csv (per cluster: CH node, its cell, high or not, the cluster it sends to, 0 for the BS, LoRa hops, load, size).
"""
import argparse, collections, csv, heapq, json, math, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
from p0_ch import centre, load  # noqa: E402

NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]   # in turning order around a cell


def nbrs(h):
    return [(h[0] + d[0], h[1] + d[1]) for d in NB]


class Ctx:
    """Inputs and the results of every step."""

    def __init__(self, cells_dir, map_dir, m, a):
        self.a, self.m = a, m
        summ, info, cells, adj, cand, _ = load(cells_dir, m)
        self.R, self.info, self.adj = summ["R"], info, adj
        self.spacing = math.sqrt(3) * self.R              # centre to centre of two adjacent cells
        self.cells = [c for c in cells if adj[c]]          # networked: nodes and at least one CGW pair
        self.n = {c: int(info[c]["nodes"]) for c in self.cells}
        mj = json.load(open(f"{map_dir}/{m}/map.json"))
        self.bs = np.array(mj["bs"], float)
        self.nodes = {}
        for r in csv.DictReader(open(f"{cells_dir}/{m}-nodes.csv")):
            self.nodes[int(r["node"])] = (float(r["x"]), float(r["y"]), (int(r["q"]), int(r["r"])), float(r["cap"]))
        self.lakes = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{map_dir}/{m}/domain-cells.csv"))
                      if r["type"] == "lake"]                # drawing only: the algorithm has no landmark map
        self.steps = {}


def step1(c):
    """LoRa candidates, LoRa graph, hops to the BS."""
    a = c.a
    rng = np.random.default_rng(a.seed)
    lora = sorted(j for j, v in c.nodes.items() if v[3] > 0.5 and v[2] in set(c.cells))
    high = {j for j in lora if rng.random() < a.high}
    xy = np.array([c.nodes[j][:2] for j in lora] + [c.bs])
    rng_m = np.array([a.range_high if j in high else a.range_ground for j in lora] + [a.range_high]) * 1000
    d = np.linalg.norm(xy[:, None] - xy[None], axis=2)
    link = (d <= np.minimum(rng_m[:, None], rng_m[None])) & ~np.eye(len(xy), dtype=bool)
    hops = np.full(len(xy), -1)
    hops[-1] = 0
    front = [len(xy) - 1]
    while front:
        nxt = []
        for u in front:
            for v in np.flatnonzero(link[u] & (hops < 0)):
                hops[v] = hops[u] + 1
                nxt.append(v)
        front = nxt
    keep = [j for k, j in enumerate(lora) if 0 < hops[k] <= a.max_hops]
    edges = [(lora[u] if u < len(lora) else "BS", lora[v] if v < len(lora) else "BS")
             for u, v in zip(*np.nonzero(np.triu(link)))]
    c.lora, c.high = keep, high
    c.lora_hops = {j: int(hops[k]) for k, j in enumerate(lora) if hops[k] > 0}
    c.steps[1] = dict(lora=len(lora), high=len(high), reachable=len(keep), dropped=len(lora) - len(keep), links=len(edges),
                      hops=dict(collections.Counter(int(h) for h in hops[:-1] if h > 0)))
    c.lora_all, c.lora_edges = lora, edges


def step2(c):
    """Empty area and depth."""
    land = set(c.cells)
    qs, rs = [h[0] for h in land], [h[1] for h in land]
    box = {(q, r) for q in range(min(qs) - 2, max(qs) + 3) for r in range(min(rs) - 2, max(rs) + 3)}
    empty = box - land
    seen, holes, filled = set(), [], set()
    for e in sorted(empty):
        if e in seen:
            continue
        comp, todo, outer = {e}, [e], False
        seen.add(e)
        while todo:
            h = todo.pop()
            for g in nbrs(h):
                if g not in box:
                    outer = True
                elif g in empty and g not in seen:
                    seen.add(g); comp.add(g); todo.append(g)
        if not outer:
            holes.append(comp)
            if len(comp) < c.a.void:
                filled |= comp
    area = land | filled                       # cells the UAV may count as networked
    depth, todo = {}, collections.deque()
    for h in area:
        if any(g not in area for g in nbrs(h)):
            depth[h] = 1
            todo.append(h)
    while todo:
        h = todo.popleft()
        for g in nbrs(h):
            if g in area and g not in depth:
                depth[g] = depth[h] + 1
                todo.append(g)
    c.area, c.filled, c.depth, c.empty = area, filled, depth, (box - area)
    c.steps[2] = dict(networked=len(land), filled=len(filled), holes=len(holes), hole_sizes=sorted(len(h) for h in holes),
                      max_depth=max(depth.values()), depth=dict(sorted(collections.Counter(depth.values()).items())))


def step3(c):
    """Middle axis: local maxima of depth as anchors, distance-ordered thinning of the whole networked area, spur pruning."""
    dep = lambda h: c.depth.get(h, 0)  # noqa: E731
    axis0 = set()
    for h in c.area:
        for d in NB[:3]:
            u, v = dep((h[0] + d[0], h[1] + d[1])), dep((h[0] - d[0], h[1] - d[1]))
            if dep(h) >= u and dep(h) >= v and (dep(h) > u or dep(h) > v):
                axis0.add(h)
                break
    axis = set(c.area)

    def simple(h):
        """Removing h keeps the set and the empty area as they were around h: its axis neighbours form one run and it has an empty side."""
        ring = [g in axis for g in nbrs(h)]
        return not all(ring) and sum(1 for i in range(6) if ring[i] and not ring[i - 1]) == 1

    heap = [(dep(h), h) for h in axis]
    heapq.heapify(heap)
    while heap:
        _, h = heapq.heappop(heap)
        if h in axis and h not in axis0 and simple(h):
            axis.discard(h)
            for g in nbrs(h):
                if g in axis:
                    heapq.heappush(heap, (dep(g), g))
    thin = set(axis)
    pruned = []

    def one_wide():
        """Remove corner cells: simple cells with two or more axis neighbours, so lines become one cell wide."""
        heap = [(dep(h), h) for h in axis]
        heapq.heapify(heap)
        while heap:
            _, h = heapq.heappop(heap)
            if h in axis and sum(g in axis for g in nbrs(h)) >= 2 and simple(h):
                axis.discard(h)
                for g in nbrs(h):
                    if g in axis:
                        heapq.heappush(heap, (dep(g), g))

    one_wide()
    while True:
        deg = {h: sum(g in axis for g in nbrs(h)) for h in axis}
        cut = []
        for e in sorted(h for h in axis if deg[h] == 1):
            path, prev, cur, end = [e], None, e, None
            while True:
                nx = [g for g in nbrs(cur) if g in axis and g != prev]
                if len(nx) != 1:
                    break
                if deg[nx[0]] >= 3:
                    end = nx[0]
                    break
                prev, cur = cur, nx[0]
                path.append(cur)
                if deg[cur] == 1:          # the whole piece is one line: keep it
                    break
            if end is None:
                continue
            bump = len(path) <= dep(end)     # the branch stays inside the junction's inscribed disc: a bump of the edge
            short = len(path) * c.spacing < c.a.min_len
            narrow = max(dep(h) for h in path) * c.spacing < c.a.min_width / 2
            if bump or short or narrow:
                cut.append(path)
        if not cut:
            break
        for path in cut:
            pruned += [h for h in path if h in axis]
            axis -= set(path)
        one_wide()
    c.axis0, c.thin, c.axis, c.pruned = axis0, thin, axis, pruned
    deg = {h: sum(g in axis for g in nbrs(h)) for h in axis}
    comps = 0
    left = set(axis)
    while left:
        comps += 1
        todo = [left.pop()]
        while todo:
            h = todo.pop()
            for g in nbrs(h):
                if g in left:
                    left.discard(g); todo.append(g)
    c.steps[3] = dict(anchors=len(axis0), thinned=len(thin), pruned=len(pruned), axis=len(axis), pieces=comps,
                      ends=sum(v == 1 for v in deg.values()), junctions=len(groups(c, {h for h in axis if deg[h] >= 3})))


def groups(c, cells):
    """Pieces of a set of cells on the lattice (adjacent junction cells, e.g. a triangle of three, make one junction)."""
    left, out = set(cells), []
    while left:
        g = {left.pop()}
        todo = list(g)
        while todo:
            h = todo.pop()
            for x in nbrs(h):
                if x in left:
                    left.discard(x); g.add(x); todo.append(x)
        out.append(g)
    return out


def bfs(sources, step):
    """Multi-source BFS; step(h) gives the cells one move from h. Returns hops and parent."""
    d, par, todo = {}, {}, collections.deque()
    for h in sources:
        if h not in d:
            d[h], par[h] = 0, None
            todo.append(h)
    while todo:
        h = todo.popleft()
        for g in step(h):
            if g not in d:
                d[g], par[g] = d[h] + 1, h
                todo.append(g)
    return d, par


def cheapest(src, dst, step, cost):
    """Dijkstra path src -> dst, entering cell h costs cost(h)."""
    d, par, heap = {src: 0.0}, {src: None}, [(0.0, src)]
    while heap:
        k, h = heapq.heappop(heap)
        if h == dst:
            break
        if k > d[h]:
            continue
        for g in step(h):
            v = k + cost(g)
            if v < d.get(g, math.inf) - 1e-12:
                d[g], par[g] = v, h
                heapq.heappush(heap, (v, g))
    path = [dst]
    while par[path[-1]] is not None:
        path.append(par[path[-1]])
    return path[::-1]


def trace(par, h):
    out = [h]
    while par[out[-1]] is not None:
        out.append(par[out[-1]])
    return out


def step4(c):
    """Trunk by the double sweep, branches, lanes where the area is too wide."""
    a = c.a
    ax = set(c.axis)
    on_axis = lambda h: [g for g in nbrs(h) if g in ax]  # noqa: E731
    deg = {h: len(on_axis(h)) for h in ax}
    ends = sorted(h for h in ax if deg[h] == 1) or sorted(ax)
    far = lambda h: float(np.linalg.norm(np.array(centre(h, c.R)) - c.bs))  # noqa: E731
    s0 = min(ax, key=lambda h: (far(h), h))
    d0, _ = bfs([s0], on_axis)
    A = max(ends, key=lambda h: (d0[h], h))
    dA, _ = bfs([A], on_axis)
    B = max((h for h in (ends if len(ends) > 1 else sorted(ax)) if h != A), key=lambda h: (dA[h], h))
    top = max(c.depth.values())
    trunk = cheapest(A, B, on_axis, lambda h: 1 + a.deep * (1 - c.depth.get(h, 0) / top))
    if far(trunk[-1]) < far(trunk[0]):
        trunk.reverse()
    c.offmax = a.relay_hops + int(a.cov // c.spacing)
    net = set(c.cells)
    cgw = lambda h: c.adj[h]  # noqa: E731
    full, lanes, rounds = set(ax), [], []
    while True:
        off, par = bfs(sorted(h for h in full if h in net), cgw)
        beyond = {h for h in net if off.get(h, math.inf) > c.offmax}
        rounds.append(len(beyond))
        if not beyond or len(lanes) >= 20:
            break
        piece = max(groups_on(beyond, lambda h: [g for g in c.adj[h] if g in beyond]), key=lambda g: (len(g), min(g)))
        inside = lambda h: [g for g in c.adj[h] if g in piece]  # noqa: E731
        e0 = min(piece, key=lambda h: (off[h], h))
        dd, _ = bfs([e0], inside)
        A2 = max(piece, key=lambda h: (dd[h], h))
        dd, pp = bfs([A2], inside)
        B2 = max(piece, key=lambda h: (dd[h], h))
        lane = trace(pp, B2)
        join = min(lane, key=lambda h: (off[h], h))
        link = trace(par, join)[1:]           # from the lane back to the axis, without the lane cell itself
        lanes.append(dict(lane=lane, link=link))
        full |= set(lane) | set(link)
    c.off_before = bfs(sorted(h for h in ax if h in net), cgw)[0]
    c.off = off
    rest = full - set(trunk)
    branches = []
    for g in groups(c, rest):
        att = sorted({k for k, t in enumerate(trunk) if any(x in g for x in nbrs(t))})
        branches.append(dict(cells=g, attach=att))
    c.trunk, c.branches, c.lanes, c.full = trunk, branches, lanes, full
    c.ends_AB = (A, B)
    c.steps[4] = dict(trunk=len(trunk), trunk_m=round((len(trunk) - 1) * c.spacing), branches=len(branches),
                      branch_cells=sorted((len(b["cells"]) for b in branches), reverse=True),
                      rings=sum(len(b["attach"]) > 1 for b in branches), offmax=c.offmax,
                      beyond_before=rounds[0], lanes=len(lanes), lane_cells=sum(len(L["lane"]) + len(L["link"]) for L in lanes),
                      beyond_after=rounds[-1], max_offset=max(off.get(h, -1) for h in net))


def step5(c):
    """Estimated tour: productive order over the axis cells, transit legs, smoothed flight path."""
    a = c.a
    G, TS = c.full, set(c.trunk)
    on_g = lambda h: [g for g in nbrs(h) if g in G]  # noqa: E731
    area_step = lambda h: [g for g in nbrs(h) if g in c.area]  # noqa: E731
    cache = {}

    def hop(u, v):
        if u not in cache:
            cache[u] = bfs([u], area_step)
        return cache[u][0].get(v, math.inf)

    kids, seen = collections.defaultdict(list), set(TS)
    for t in c.trunk:                       # depth-first trees over the non-trunk cells, entered from the trunk in its order
        stack = [(t, None)]
        while stack:
            h, came = stack.pop()
            nxt = [g for g in on_g(h) if g not in seen]
            straight = (2 * h[0] - came[0], 2 * h[1] - came[1]) if came else None
            nxt.sort(key=lambda g: (g != straight, g))
            for g in reversed(nxt):
                if g not in seen:
                    seen.add(g)
                    kids[h].append(g)
                    stack.append((g, h))
        # kids of a cell were appended in the order they were reached; a child reached deeper first is fine for a start

    def order():
        out = []

        def visit(h):
            out.append(h)
            for g in kids[h]:
                visit(g)
        for t in c.trunk:
            out.append(t)
            for g in kids[t]:
                visit(g)
        return out

    def length(o):
        return sum(hop(u, v) for u, v in zip(o, o[1:]))

    import itertools
    import sys as _s
    _s.setrecursionlimit(10000)
    o = order()
    best = length(o)
    first = best
    better = True
    while better:
        better = False
        for h in [x for x in o if len(kids[x]) >= 2]:
            ks = kids[h]
            perms = itertools.permutations(ks) if len(ks) <= 5 else [tuple(ks), tuple(reversed(ks))]
            for pm in perms:
                kids[h] = list(pm)
                v = length(order())
                if v < best - 1e-9:
                    best, ks, better = v, list(pm), True
            kids[h] = list(ks)
    o = order()
    legs, flight, curves, f = fly(c, o, lambda u, v: trace(cache[u][1], v)[::-1])
    c.order, c.legs, c.flight, c.curves = o, legs, flight, curves
    c.pos = {h: k for k, h in enumerate(o)}
    c.steps[5] = dict(productive=len(o), transit_hops=f["transit"], start_hops=first, hops=best, flight_hops=len(flight) - 1,
                      flight_km=round(f["L"] / 1000, 2), productive_km=round((len(o) - 1 - sum(1 for _, t in legs if t)) * c.spacing
                                                                              / 1000, 2),
                      transit_km=round(sum(len(p) - 1 for p, t in legs if t) * c.spacing / 1000, 2),
                      corners=f["corners"], tight=f["tight"], turnarounds=f["turnaround"])


def fly(c, o, path_to):
    """Legs between consecutive cells of a productive order (a transit leg path_to(u, v) where they are not adjacent) and the
    smoothed flight path: every productive piece and every transit leg simplified and its corners rounded (step 5)."""
    a = c.a
    legs, transit = [], 0
    for u, v in zip(o, o[1:]):
        if v in nbrs(u):
            legs.append(([u, v], False))
        else:
            path = path_to(u, v)
            legs.append((path, True))
            transit += len(path) - 1
    flight = [o[0]] + [h for path, _ in legs for h in path[1:]]
    runs = []                                   # maximal pieces of productive legs, and every transit leg on its own
    for path, tr in legs:
        if runs and not tr and not runs[-1][1]:
            runs[-1][0].extend(path[1:])
        else:
            runs.append((list(path), tr))
    tol = max(0.6 * c.R, a.turn / 2)
    curves, tight, turnaround, corners, L, prev = [], 0, 0, 0, 0.0, None
    for cells, tr in runs:
        simple = douglas_peucker([np.array(centre(h, c.R)) for h in cells], tol)
        cu, t1, b1 = fillet(simple, a.turn)
        corners += len(simple) - 2
        tight, turnaround = tight + t1, turnaround + b1
        if prev is not None:                    # the joint between two pieces
            u, v = prev[-1] - prev[-2], simple[1] - simple[0]
            cosang = float(u @ v) / (float(np.linalg.norm(u)) * float(np.linalg.norm(v)) + 1e-12)
            turnaround += cosang < math.cos(math.radians(150))
        prev = simple
        curves.append((np.array(cu), tr))
        L += sum(float(np.linalg.norm(q - p)) for p, q in zip(cu, cu[1:]))
    L += turnaround * math.pi * a.turn
    return legs, flight, curves, dict(transit=transit, L=L, corners=corners, tight=tight, turnaround=turnaround)


def douglas_peucker(pts, tol):
    if len(pts) < 3:
        return list(pts)
    p, q = pts[0], pts[-1]
    d = q - p
    n = float(np.linalg.norm(d))
    if n < 1e-9:
        dist = [float(np.linalg.norm(x - p)) for x in pts]
    else:
        dist = [abs(float(d[0] * (x - p)[1] - d[1] * (x - p)[0])) / n for x in pts]
    k = int(np.argmax(dist))
    if dist[k] <= tol:
        return [p, q]
    return douglas_peucker(pts[:k + 1], tol)[:-1] + douglas_peucker(pts[k:], tol)


def fillet(pts, r):
    """Round every corner with an arc of radius r, smaller where the legs are too short (tight); a reversal over 150 degrees
    stays a point (turn-around)."""
    out, tight, back = [pts[0]], 0, 0
    for i in range(1, len(pts) - 1):
        p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
        u, v = p0 - p1, p2 - p1
        lu, lv = float(np.linalg.norm(u)), float(np.linalg.norm(v))
        if lu < 1e-9 or lv < 1e-9:
            continue
        u, v = u / lu, v / lv
        inner = math.acos(max(-1.0, min(1.0, float(u @ v))))     # angle between the legs at the corner
        turn = math.pi - inner
        if turn < 1e-3:
            out.append(p1)
            continue
        if turn > math.radians(150):
            back += 1
            out.append(p1)
            continue
        t = r * math.tan(turn / 2)
        lim = 0.5 * min(lu, lv)
        rr = r
        if t > lim:
            tight += 1
            t, rr = lim, lim / math.tan(turn / 2)
        a0, b0 = p1 + u * t, p1 + v * t
        w = u + v
        w = w / float(np.linalg.norm(w))
        o = p1 + w * (rr / math.sin(inner / 2))
        a_ang, b_ang = math.atan2(*(a0 - o)[::-1]), math.atan2(*(b0 - o)[::-1])
        dang = (b_ang - a_ang + math.pi) % (2 * math.pi) - math.pi
        for k in range(9):
            g = a_ang + dang * k / 8
            out.append(o + rr * np.array([math.cos(g), math.sin(g)]))
    out.append(pts[-1])
    return out, tight, back


def moore(U, s, k0, cap=200000):
    """Closed walk over the cells of U along one of its boundaries (6-neighbour lattice), from cell s whose neighbour in direction
    k0 is outside U, on the side of that neighbour: Moore-neighbour tracing, the outside kept on the same hand. A line one cell
    wide is walked out and back, a fat piece around its edge. Stops when the first move comes again."""
    def move(p, k):
        for t in range(1, 7):
            j = (k + t) % 6
            g = (p[0] + NB[j][0], p[1] + NB[j][1])
            if g in U:
                b = (p[0] + NB[j - 1][0], p[1] + NB[j - 1][1])
                return g, NB.index((b[0] - g[0], b[1] - g[1]))
        return None
    first = move(s, k0)
    if first is None:
        return [s]
    st, cells = first, []
    for _ in range(cap):
        cells.append(st[0])
        st = move(*st)
        if st == first:
            return [s] + cells[:-1] if cells[-1] == s else cells
    raise RuntimeError("boundary walk did not close")


def tree_walk(edges, root):
    """Out-and-back walk over a tree given by its edges, from root back to root."""
    adj = collections.defaultdict(list)
    for u, v in edges:
        adj[u].append(v); adj[v].append(u)
    out, seen = [], {root}

    def go(h):
        out.append(h)
        for g in sorted(adj[h]):
            if g not in seen:
                seen.add(g)
                go(g)
                out.append(h)
    go(root)
    return out


def step4p(c):
    """Pass region and closed route, the variant of step 4 (chatlog 512): where the networked area is wider than one pass covers,
    a pass runs along each side of it (the main axis pushed to one side, a parallel secondary axis on the other), in place of a
    trunk through the middle with lanes; narrow parts keep their middle axis line."""
    a = c.a
    om = c.offmax = a.relay_hops + int(a.cov // c.spacing)
    L = om + 1                                      # a pass this deep still reaches the cells at the edge (depth 1)
    dep = lambda h: c.depth.get(h, 0)  # noqa: E731
    net = set(c.cells)
    cgw = lambda h: c.adj[h]  # noqa: E731
    area_step = lambda h: [g for g in nbrs(h) if g in c.area]  # noqa: E731
    wides = []
    for g in sorted(groups(c, {h for h in c.area if dep(h) >= L}), key=min):
        D = max(dep(h) for h in g)
        if D <= L or not a.side_passes:             # one pass through the middle reaches both edges
            continue
        p = max(1, L - a.slack)                     # side passes nearer the edge than needed, to reach the teeth of the edge,
        if D <= L + om:                             # but no nearer than one ring reaching the middle allows
            p = max(p, D - om)
        rings = [p]
        while rings[-1] + om < D:                   # inner rings, each reaching the one outside it, the last the middle
            rings.append(min(rings[-1] + 2 * om + 1, D - om))
        W, front = set(g), set(g)
        for _ in range(L - p):
            front = {x for h in front for x in nbrs(h) if x in c.area and x not in W}
            W |= front
        wides.append(dict(core=g, D=D, p=p, rings=rings, cells=W))
    Wall = set().union(*(w["cells"] for w in wides))
    U = Wall | set(c.axis)
    balls = {}

    def ball(h):
        """Networked cells within the lateral offset of h, in CGW hops."""
        if h not in balls:
            d = {h: 0} if h in net else {}
            todo = collections.deque(d)
            while todo:
                x = todo.popleft()
                if d[x] < om:
                    for y in c.adj[x]:
                        if y not in d:
                            d[y] = d[x] + 1
                            todo.append(y)
            balls[h] = set(d)
        return balls[h]

    def simple(h):
        ring = [g in U for g in nbrs(h)]
        return any(ring) and not all(ring) and sum(1 for i in range(6) if ring[i] and not ring[i - 1]) == 1

    route = {h for h in U if any(g not in U for g in nbrs(h))}       # cells the walk will fly over
    cnt = collections.Counter(x for h in route for x in ball(h))
    peeled, changed = [], True
    while changed:                                  # drop axis cells that only duplicate what the side passes reach
        changed = False
        for h in sorted(U - Wall, key=lambda h: (dep(h), h)):
            if h not in U or not simple(h) or any(cnt[x] <= 1 for x in ball(h)):
                continue
            U.discard(h)
            peeled.append(h)
            if h in route:
                route.discard(h)
                cnt.subtract(ball(h))
            for g in nbrs(h):
                if g in U and g not in route:
                    route.add(g)
                    cnt.update(ball(g))
            changed = True
    walk = moore(U, min(U), NB.index((-1, 0)))
    qs, rs = [h[0] for h in U], [h[1] for h in U]
    box = {(q, r) for q in range(min(qs) - 1, max(qs) + 2) for r in range(min(rs) - 1, max(rs) + 2)}
    holes = [g for g in groups_on(box - U, lambda h: [x for x in nbrs(h) if x in box and x not in U])
             if all(x in box for h in g for x in nbrs(h))]
    def join(walk, Q):
        """The walk with the closed walk Q spliced in at the two cells nearest each other, or None when Q reaches no networked
        cell beyond the lateral offset of the walk."""
        off = bfs(sorted(h for h in set(walk) if h in net), cgw)[0]
        if all(off.get(x, math.inf) <= om for q in Q for x in ball(q)):
            return None
        d, par = bfs(sorted(set(walk)), area_step)
        y = min(Q, key=lambda h: (d.get(h, math.inf), h))
        x = trace(par, y)[-1]
        i, j = walk.index(x), Q.index(y)
        return walk[:i + 1] + Q[j:] + Q[:j] + walk[i:]
    rings = []
    for hole in sorted(holes, key=min):             # a ring of side passes around an enclosed hole
        rim = {x for h in hole for x in nbrs(h) if x in U}
        if rim <= set(walk):
            continue
        s2 = min(rim - set(walk))
        Q = moore(U, s2, next(k for k in range(6) if (s2[0] + NB[k][0], s2[1] + NB[k][1]) in hole))
        nw = join(walk, Q)
        if nw is not None:
            walk = nw
            rings.append(len(Q))
    inner = []
    for w in wides:                                 # inner rings of a piece too wide for one ring, outermost first
        for p in w["rings"][1:]:
            for g in sorted(groups(c, {h for h in w["core"] if dep(h) >= p}), key=min):
                Q = moore(g, min(g), NB.index((-1, 0)))
                nw = join(walk, Q)
                if nw is not None:
                    walk = nw
                    inner.append(Q)
    off_before = bfs(sorted(h for h in set(walk) if h in net), cgw)[0]
    lanes = []
    while len(lanes) < 20:                          # what the passes still miss: out-and-back lanes, as step 4
        off, par = bfs(sorted(h for h in set(walk) if h in net), cgw)
        beyond = {h for h in net if off.get(h, math.inf) > om}
        if not beyond:
            break
        piece = max(groups_on(beyond, lambda h: [g for g in c.adj[h] if g in beyond]), key=lambda g: (len(g), min(g)))
        inside = lambda h: [g for g in c.adj[h] if g in piece]  # noqa: E731
        e0 = min(piece, key=lambda h: (off[h], h))
        dd, _ = bfs([e0], inside)
        A2 = max(piece, key=lambda h: (dd[h], h))
        dd, pp = bfs([A2], inside)
        lane = trace(pp, max(piece, key=lambda h: (dd[h], h)))
        join = min(lane, key=lambda h: (off[h], h))
        link = trace(par, join)                     # join ... a cell of the walk
        sub = tree_walk(list(zip(lane, lane[1:])) + list(zip(link, link[1:])), link[-1])
        i = walk.index(link[-1])
        walk = walk[:i] + sub + walk[i + 1:]
        lanes.append(dict(lane=lane, link=link[1:-1]))
    c.off_before, c.off = off_before, bfs(sorted(h for h in set(walk) if h in net), cgw)[0]
    c.wides, c.U, c.peeled, c.walk, c.lanes, c.full, c.inner = wides, U, peeled, walk, lanes, set(walk), inner
    c.steps[4] = dict(route="passes", offmax=om, pass_depth=L, wide=len(wides),
                      wide_pieces=[dict(D=w["D"], rings=w["rings"], cells=len(w["cells"])) for w in wides],
                      region=len(U), peeled=len(peeled), walk=len(walk), hole_rings=rings, inner_rings=[len(Q) for Q in inner],
                      beyond_before=sum(off_before.get(h, math.inf) > om for h in net),
                      lanes=len(lanes), lane_cells=sum(len(L_["lane"]) + len(L_["link"]) for L_ in lanes),
                      max_offset=max(c.off.get(h, -1) for h in net))


def step5p(c):
    """Route of the variant (chatlog 512): the closed walk of step 4p, started where the whole flight from the BS and back is
    shortest; the productive order keeps the first visit of every cell, a cell met again lies on a transit leg, and the flight
    ends at the last new cell and goes straight back to the BS."""
    area_step = lambda h: [g for g in nbrs(h) if g in c.area]  # noqa: E731
    cache = {}

    def from_(u):
        if u not in cache:
            cache[u] = bfs([u], area_step)
        return cache[u]
    bsd = {h: float(np.linalg.norm(np.array(centre(h, c.R)) - c.bs)) for h in c.full}
    best = None
    for rev in (False, True):
        w = c.walk[::-1] if rev else c.walk
        for r in range(len(w)):
            seen, o = set(), []
            for h in w[r:] + w[:r]:
                if h not in seen:
                    seen.add(h)
                    o.append(h)
            hops = sum(1 if v in nbrs(u) else from_(u)[0][v] for u, v in zip(o, o[1:]))
            key = (round(hops * c.spacing + bsd[o[0]] + bsd[o[-1]], 3), rev, r)
            if best is None or key < best[0]:
                best = (key, o)
    o = best[1]
    legs, flight, curves, f = fly(c, o, lambda u, v: trace(from_(u)[1], v)[::-1])
    c.order, c.legs, c.flight, c.curves = o, legs, flight, curves
    c.pos = {h: k for k, h in enumerate(o)}
    c.bs_legs = (bsd[o[0]], bsd[o[-1]])
    c.steps[5] = dict(productive=len(o), transit_hops=f["transit"], flight_hops=len(flight) - 1, flight_km=round(f["L"] / 1000, 2),
                      productive_km=round((len(o) - 1 - sum(1 for _, t in legs if t)) * c.spacing / 1000, 2),
                      transit_km=round(sum(len(p) - 1 for p, t in legs if t) * c.spacing / 1000, 2),
                      corners=f["corners"], tight=f["tight"], turnarounds=f["turnaround"],
                      bs_in_km=round(c.bs_legs[0] / 1000, 2), bs_out_km=round(c.bs_legs[1] / 1000, 2),
                      reversed=best[0][1], start=best[0][2])


def step6(c):
    """Projection of every networked cell onto the tour: nearest axis cell in CGW hops, ties to the earlier on the tour."""
    net = set(c.cells)
    heap = [(0, c.pos[h], h, h) for h in c.order if h in net]
    heapq.heapify(heap)
    proj = {}
    while heap:
        d, p, h, root = heapq.heappop(heap)
        if h in proj:
            continue
        proj[h] = (root, p, d)
        for g in c.adj[h]:
            if g not in proj:
                heapq.heappush(heap, (d + 1, p, g, root))
    c.proj = proj
    offs = collections.Counter(v[2] for v in proj.values())
    per = collections.Counter(v[0] for v in proj.values())
    c.steps[6] = dict(cells=len(proj), missing=len(net) - len(proj), offsets=dict(sorted(offs.items())),
                      cells_per_axis_cell=round(len(proj) / max(1, len(per)), 1), most_on_one=max(per.values()))


def step7(c):
    """Backward dynamic program over the cuts of the tour; CH and LoRa parent of every cluster chosen with the cuts."""
    from matplotlib.path import Path
    from scipy.spatial import ConvexHull
    from scipy.spatial import QhullError
    a = c.a
    P, order = len(c.order), c.order
    area1 = 1.5 * math.sqrt(3) * c.R ** 2
    target = a.size or max(1, round(2.08e6 / area1))
    cap = a.lora_bytes // a.cell_bytes
    H = a.max_hops
    at = [[] for _ in range(P)]
    for h, (root, p, d) in c.proj.items():
        at[p].append(h)
    far = [sum(c.proj[h][2] > c.offmax for h in at[k]) for k in range(P)]
    s_ = [0.0] * P
    for k in range(1, P):
        s_[k] = s_[k - 1] + (c.spacing if order[k] in nbrs(order[k - 1]) else 0.0)
    xy = {h: centre(h, c.R) for h in c.proj}
    cand_at = [[] for _ in range(P)]
    for j in c.lora:
        h = c.nodes[j][2]
        if h in c.proj:
            cand_at[c.proj[h][1]].append(j)
    nb, hears_bs = collections.defaultdict(set), set()
    for u, v in c.lora_edges:
        if "BS" in (u, v):
            hears_bs.add(v if u == "BS" else u)
        else:
            nb[u].add(v); nb[v].add(u)
    dep = [c.depth.get(h, 0) for h in order]
    pc = [np.array(centre(h, c.R)) for h in order]
    kind = [""] * (P + 1)                     # why a cut between positions k-1 and k earns the bonus
    for k in range(1, P):
        if order[k] not in nbrs(order[k - 1]):
            kind[k] = "transit"
            continue
        lo = min(dep[k - 1], dep[k])
        if lo < max(dep[max(0, k - 4):k - 1] or [0]) and lo < max(dep[k + 1:k + 4] or [0]):
            kind[k] = "neck"
            continue
        u, v = pc[k - 1] - pc[max(0, k - 3)], pc[min(P - 1, k + 2)] - pc[k]
        if np.linalg.norm(u) > 0 and np.linalg.norm(v) > 0 and float(u @ v) <= 0:
            kind[k] = "turn"
    E = np.array([centre(h, c.R) for h in c.empty]) if c.empty else np.zeros((0, 2))
    INF = math.inf
    F = [dict() for _ in range(P + 1)]
    F[P][(None, 0)] = (0.0, 0, None)
    segs = 0
    for i in range(P, 0, -1):
        st = F[i]
        if not st:
            continue
        if i == P:
            close = (0.0, (None, 0), "end")
        else:                                 # a run of r CHs closing at the BS: its CHs are 1..r hops from the BS
            close = min(((v[0] + a.w_hop * key[1] * (key[1] + 1) / 2, key, "bs") for key, v in st.items() if key[0] in hears_bs),
                        default=(INF, None, None))
        chain = collections.defaultdict(dict)
        for (ch, r), v in st.items():
            if ch is not None and r < H:
                chain[ch][r] = v
        memo = {}

        def via_chain(cp):
            if cp not in memo:
                res = {}
                for ch in nb[cp] & chain.keys():
                    for r, v in chain[ch].items():
                        if r + 1 not in res or (v[0], v[1]) < res[r + 1][:2]:
                            res[r + 1] = (v[0], v[1], (ch, r))
                memo[cp] = res
            return memo[cp]
        uf, cells, pieces = {}, [], 0

        def root(h):
            while uf[h] != h:
                uf[h] = uf[uf[h]]
                h = uf[h]
            return h
        nfar = 0
        for j in range(i - 1, -1, -1):
            for h in at[j]:
                uf[h] = h
                cells.append(h)
                pieces += 1
                for g in c.adj[h]:
                    if g in uf:
                        x, y = root(h), root(g)
                        if x != y:
                            uf[x] = y
                            pieces -= 1
            nfar += far[j]
            n = len(cells)
            if n > 2.5 * target:
                break
            mid = (j + i - 1) // 2
            ground, high = [], []
            for d in range(0, i - j):
                for k in {mid - d, mid + d}:
                    if j <= k < i:
                        for q in cand_at[k]:
                            (high if q in c.high else ground).append(q)
                if len(ground) >= 8 and len(high) >= 8:
                    break
            cands = ground[:8] + high[:8]
            if not cands:
                continue
            segs += 1
            length = s_[i - 1] - s_[j] + c.spacing
            width = n * area1 / length
            void = 0
            if n >= 3:
                pts = np.array([xy[h] for h in cells])
                try:
                    hull = ConvexHull(pts)
                    lo_, hi_ = pts.min(0), pts.max(0)
                    box = E[(E[:, 0] > lo_[0]) & (E[:, 0] < hi_[0]) & (E[:, 1] > lo_[1]) & (E[:, 1] < hi_[1])]
                    if len(box):
                        void = int(Path(pts[hull.vertices]).contains_points(box, radius=-1e-6).sum())
                except QhullError:
                    pass
            cost = (a.w_shape * (max(0.0, a.min_len - length) / a.min_len + max(0.0, a.min_width - width) / a.min_width + nfar)
                    + a.w_void * void / n + a.w_split * (pieces - 1) + a.w_bal * ((n - target) / target) ** 2
                    - (a.bonus if j > 0 and kind[j] else 0.0))
            m = np.array(pc[mid])
            for cp in cands:
                v_mid = a.w_mid * float(np.linalg.norm(np.array(c.nodes[cp][:2]) - m)) / 1000
                opts = []
                if close[0] < INF and n <= cap:
                    opts.append(((cp, 1), close[0] + cost + v_mid, n, (i, close[1], close[2])))
                for r2, (v0, L0, key) in via_chain(cp).items():
                    if n + L0 <= cap:
                        opts.append(((cp, r2), v0 + cost + v_mid, n + L0, (i, key, "up")))
                for key, v, L, back in opts:
                    old = F[j].get(key)
                    if old is None or (v, L) < old[:2]:
                        F[j][key] = (v, L, back)
    finals = [(v[0] + a.w_hop * key[1] * (key[1] + 1) / 2, key) for key, v in F[0].items() if key[0] in hears_bs]
    if not finals:
        c.clusters, c.steps[7] = [], dict(feasible=False, segments=segs, target=target)
        return
    total, key = min(finals)
    out, j, parent = [], 0, "BS"
    while True:
        v, L, back = F[j][key]
        i, nkey, mode = back
        out.append(dict(span=(j, i), ch=key[0], parent=parent, load=L,
                        cells=sorted(h for k in range(j, i) for h in at[k])))
        if mode == "end":
            break
        parent = key[0] if mode == "up" else "BS"
        j, key = i, nkey
    idx = {o["ch"]: k for k, o in enumerate(out)}
    for o in out:
        hops, x = 1, o["parent"]
        while x != "BS":
            hops, x = hops + 1, out[idx[x]]["parent"]
        o["hops"] = hops
    c.clusters, c.cut_kind, c.target, c.cap, c.s_ = out, kind, target, cap, s_
    c.cluster_of = {h: k for k, o in enumerate(out) for h in o["cells"]}
    c.after7 = (dict(c.cluster_of), [dict(o) for o in out])
    sizes = [len(o["cells"]) for o in out]
    c.steps[7] = dict(feasible=True, clusters=len(out), target=target, sizes=sizes, cost=round(total, 3), segments=segs,
                      cut_kinds=dict(collections.Counter(kind[o["span"][0]] or "plain" for o in out[1:])),
                      to_bs=sum(o["parent"] == "BS" for o in out), max_hops=max(o["hops"] for o in out),
                      max_load=max(o["load"] for o in out), cap=cap)


def one_piece(c, cells):
    cells = set(cells)
    if not cells:
        return True
    start = next(iter(cells))
    seen, todo = {start}, [start]
    while todo:
        h = todo.pop()
        for g in c.adj[h]:
            if g in cells and g not in seen:
                seen.add(g); todo.append(g)
    return len(seen) == len(cells)


def loads(c):
    """Cells each CH reports: its cluster plus the clusters sending through it (parent index None is the BS)."""
    L = {k: len(o["cells"]) for k, o in enumerate(c.clusters)}
    for k in sorted(range(len(c.clusters)), key=lambda k: -c.clusters[k]["hops"]):
        p = c.clusters[k]["up"]
        if p is not None:
            L[p] += L[k]
    for k, o in enumerate(c.clusters):
        o["load"] = L[k]


def step8(c):
    """Connectivity of every cluster on the CGW pairs, then balance along chains of touching clusters."""
    a = c.a
    K = len(c.clusters)
    idx = {o["ch"]: k for k, o in enumerate(c.clusters)}
    for o in c.clusters:
        o["up"] = None if o["parent"] == "BS" else idx[o["parent"]]
    own = dict(c.cluster_of)
    before = c.before8 = dict(own)
    chcell = {k: c.nodes[o["ch"]][2] for k, o in enumerate(c.clusters)}
    size = collections.Counter(own.values())
    split_moved, changed = 0, True
    while changed:
        changed = False
        for k in range(K):
            mem = {h for h in own if own[h] == k}
            ps = groups_on(mem, lambda h: [g for g in c.adj[h] if g in mem])
            for p in ps:
                if chcell[k] in p:
                    continue
                cnt = collections.Counter(own[g] for h in p for g in c.adj[h] if g not in p and own[g] != k)
                if not cnt:
                    continue
                y = max(cnt, key=lambda y: (cnt[y], -size[y], -y))
                for h in p:
                    own[h] = y
                size[k] -= len(p); size[y] += len(p)
                split_moved += len(p)
                changed = True
    limit = round(a.over * c.target)

    def give(x, y):
        mem = {h for h in own if own[h] == x}
        ys = {h for h in own if own[h] == y}
        j, i = c.clusters[y]["span"]
        dy, _ = bfs([h for h in c.order[j:i] if h in ys], lambda h: [g for g in c.adj[h] if g in ys])
        opts = sorted(((sum(own.get(g) == y for g in c.adj[h]), h) for h in mem if h != chcell[x]), reverse=True)
        for ny, h in opts:
            if ny == 0:
                break
            near = 1 + min((dy[g] for g in c.adj[h] if g in dy), default=99)
            if near <= c.offmax and one_piece(c, mem - {h}):  # balance (Y7) never breaks the lateral offset (Y4)
                return h
        return None
    moves, blocked = 0, set()
    while max(size.values()) > limit and moves < 20 * K:
        x0 = max(size, key=lambda k: (size[k], -k))
        touch = collections.defaultdict(set)
        for h, k in own.items():
            for g in c.adj[h]:
                if own[g] != k:
                    touch[k].add(own[g])
        prev, todo, found = {x0: None}, collections.deque([x0]), None
        while todo:
            x = todo.popleft()
            if x != x0 and size[x] < limit and (x0, x) not in blocked:
                found = x
                break
            for y in sorted(touch[x]):
                if y not in prev:
                    prev[y] = x
                    todo.append(y)
        if found is None:
            break
        chain = trace(prev, found)[::-1]
        trial, ok = dict(own), True
        for x, y in zip(chain, chain[1:]):
            h = give(x, y)
            if h is None:
                ok = False
                break
            own[h] = y
        if not ok:
            own.clear(); own.update(trial)
            blocked.add((x0, found))
            continue
        size[chain[0]] -= 1; size[chain[-1]] += 1
        moves += 1
    for k, o in enumerate(c.clusters):
        o["cells"] = sorted(h for h in own if own[h] == k)
    c.cluster_of = own
    c.moved8 = {h for h in own if own[h] != before[h]}
    c.after8 = dict(own)
    loads(c)
    sizes = [len(o["cells"]) for o in c.clusters]
    c.steps[8] = dict(split_moved=split_moved, balance_moves=moves, limit=limit, sizes=sizes, moved=len(c.moved8),
                      pieces=sum(not one_piece(c, o["cells"]) for o in c.clusters), max_load=max(o["load"] for o in c.clusters),
                      cap=c.cap)


def lora_sets(c):
    nb, hears_bs = collections.defaultdict(set), set()
    for u, v in c.lora_edges:
        if "BS" in (u, v):
            hears_bs.add(v if u == "BS" else u)
        else:
            nb[u].add(v); nb[v].add(u)
    return nb, hears_bs


def step9(c):
    """Final CH of the clusters that step 8 changed: nearest the middle of the tour segment, still on the LoRa chain."""
    nb, hears_bs = lora_sets(c)
    reach = set(c.lora)
    by_cell = collections.defaultdict(list)
    for j in reach:
        by_cell[c.nodes[j][2]].append(j)
    changed = {c.cluster_of[h] for h in c.moved8} | {c.before8[h] for h in c.moved8}
    prev8 = {k: o["ch"] for k, o in enumerate(c.clusters)}
    swaps = 0
    for k in sorted(changed):
        o = c.clusters[k]
        j, i = o["span"]
        m = np.array(centre(c.order[(j + i - 1) // 2], c.R))
        kids = [q["ch"] for q in c.clusters if q["up"] == k]
        par = None if o["up"] is None else c.clusters[o["up"]]["ch"]
        ok = [q for h in o["cells"] for q in by_cell[h]
              if (q in hears_bs if par is None else q in nb[par]) and all(x in nb[q] for x in kids)]
        if not ok:
            continue
        pick = min(ok, key=lambda q: (round(float(np.linalg.norm(np.array(c.nodes[q][:2]) - m)), 1), q not in c.high, -c.nodes[q][3], q))
        if pick != o["ch"]:
            o["ch"] = pick
            swaps += 1
    c.ch_before9 = prev8
    for o in c.clusters:
        o["parent"] = "BS" if o["up"] is None else c.clusters[o["up"]]["ch"]
        o["load9"] = o["load"]
    c.steps[9] = dict(changed_clusters=len(changed), swaps=swaps, high_ch=sum(o["ch"] in c.high for o in c.clusters))


def shape(c, k, cells):
    """Metrics of cluster k holding cells."""
    from scipy.spatial import ConvexHull
    o = c.clusters[k]
    j, i = o["span"]
    area1 = 1.5 * math.sqrt(3) * c.R ** 2
    n = len(cells)
    length = c.s_[i - 1] - c.s_[j] + c.spacing
    width = n * area1 / length
    cs = set(cells)
    d, _ = bfs([h for h in c.order[j:i] if h in cs], lambda h: [g for g in c.adj[h] if g in cs])
    off = max(d.get(h, 99) for h in cells)
    far_ = sum(d.get(h, 99) > c.offmax for h in cells)
    pts = np.array([(x + c.R * math.cos(math.radians(30 + 60 * t)), y + c.R * math.sin(math.radians(30 + 60 * t)))
                    for h in cells for x, y in [centre(h, c.R)] for t in range(6)])
    hull = n * area1 / ConvexHull(pts).volume
    a = c.a
    v = (max(0.0, a.min_len - length) / a.min_len + max(0.0, a.min_width - width) / a.min_width + max(0.0, a.hull - hull) / a.hull
         + far_)
    return dict(n=n, length=round(length), width=round(width), offset=off, hull=round(hull, 3), viol=v,
                short=length < a.min_len, narrow=width < a.min_width, hollow=hull < a.hull, far=far_)


def step10(c):
    """Shape metrics per cluster and local repair by single border moves."""
    a = c.a
    own = c.cluster_of
    K = len(c.clusters)
    chcell = {k: c.nodes[o["ch"]][2] for k, o in enumerate(c.clusters)}
    mem = {k: set(o["cells"]) for k, o in enumerate(c.clusters)}
    met = {k: shape(c, k, sorted(mem[k])) for k in range(K)}
    c.shape0 = {k: dict(v) for k, v in met.items()}
    lo, hi = a.under * c.target, a.over * c.target
    repaired = set()
    for rnd in range(a.repair):
        moved = False
        for k in sorted(range(K), key=lambda k: -met[k]["viol"]):
            if met[k]["viol"] <= 1e-9:
                continue
            best = None
            for x in (h for h in mem[k] if h != chcell[k]):          # give a border cell away
                for y in {own[g] for g in c.adj[x] if own[g] != k}:
                    best = try_move(c, x, k, y, mem, met, chcell, lo, hi, best)
            for y in {own[g] for h in mem[k] for g in c.adj[h] if own[g] != k}:   # take one from a touching cluster
                for x in (h for h in mem[y] if h != chcell[y] and any(own[g] == k for g in c.adj[h])):
                    best = try_move(c, x, y, k, mem, met, chcell, lo, hi, best)
            if best is not None and best[0] < -1e-9:
                _, x, src, dst, m1, m2 = best
                mem[src].discard(x); mem[dst].add(x); own[x] = dst
                met[src], met[dst] = m1, m2
                repaired.add(x)
                moved = True
        if not moved:
            break
    for k, o in enumerate(c.clusters):
        o["cells"] = sorted(mem[k])
        o.update({kk: met[k][kk] for kk in ("length", "width", "offset", "hull")})
    loads(c)
    c.repaired, c.shape = repaired, met
    left = {kk: sum(bool(met[k][kk]) for k in range(K)) for kk in ("short", "narrow", "hollow", "far")}
    c.steps[10] = dict(repair_moves=len(repaired), violation_before=round(sum(v["viol"] for v in c.shape0.values()), 3),
                       violation_after=round(sum(v["viol"] for v in met.values()), 3), left=left,
                       sizes=[len(o["cells"]) for o in c.clusters], hull_min=min(v["hull"] for v in met.values()),
                       width_min=min(v["width"] for v in met.values()), length_min=min(v["length"] for v in met.values()),
                       offset_max=max(v["offset"] for v in met.values()), max_load=max(o["load"] for o in c.clusters),
                       max_hops=max(o["hops"] for o in c.clusters), pieces=sum(not one_piece(c, o["cells"]) for o in c.clusters))


def try_move(c, x, src, dst, mem, met, chcell, lo, hi, best):
    """Score of moving cell x from cluster src to dst (change of total violation), kept when legal and better than best."""
    if len(mem[src]) - 1 < lo or len(mem[dst]) + 1 > hi:
        return best
    a_ = mem[src] - {x}
    if not one_piece(c, a_):
        return best
    b_ = mem[dst] | {x}
    loads_ok = True
    k, extra = dst, 1
    while k is not None:                       # the load of dst and of every CH it sends through grows by one
        tot = sum(len(mem[q]) for q in subtree(c, k)) + extra
        if tot > c.cap:
            loads_ok = False
            break
        k = c.clusters[k]["up"]
    if not loads_ok:
        return best
    m1, m2 = shape(c, src, sorted(a_)), shape(c, dst, sorted(b_))
    delta = m1["viol"] + m2["viol"] - met[src]["viol"] - met[dst]["viol"]
    if best is None or delta < best[0] - 1e-12:
        return (delta, x, src, dst, m1, m2)
    return best


def subtree(c, k):
    """Clusters whose reports pass through the CH of cluster k, k included."""
    out, todo = [k], [k]
    while todo:
        q = todo.pop()
        for z, o in enumerate(c.clusters):
            if o["up"] == q:
                out.append(z); todo.append(z)
    return out


def groups_on(cells, step):
    """Pieces of a set of cells under a move function."""
    left, out = set(cells), []
    while left:
        g = {left.pop()}
        todo = list(g)
        while todo:
            h = todo.pop()
            for x in step(h):
                if x in left:
                    left.discard(x); g.add(x); todo.append(x)
        out.append(g)
    return out


def run(cells_dir, map_dir, m, a, upto=10):
    c = Ctx(cells_dir, map_dir, m, a)
    s4, s5 = (step4p, step5p) if getattr(a, "route", "trunk") == "passes" else (step4, step5)
    if getattr(a, "route", "trunk") in ("smooth", "parallel"):
        import p0_smooth
        s4, s5 = (p0_smooth.step4s, p0_smooth.step5s) if a.route == "smooth" else (p0_smooth.step4a, p0_smooth.step5a)
    for k, f in ((1, step1), (2, step2), (3, step3), (4, s4), (5, s5), (6, step6), (7, step7), (8, step8), (9, step9),
                 (10, step10)):
        if k <= upto:
            f(c)
    return c


def args(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cells_dir"); ap.add_argument("map_dir"); ap.add_argument("out")
    ap.add_argument("--map", default="pl-kego-200-disc")
    ap.add_argument("--seed", type=int, default=1, help="draw of the high LoRa nodes")
    ap.add_argument("--high", type=float, default=0.2, help="share of LoRa nodes standing high (assumed)")
    ap.add_argument("--range-ground", type=float, default=1.5, help="LoRa range of a node near the ground, km (0.86-2.05 measured)")
    ap.add_argument("--range-high", type=float, default=5.0, help="LoRa range of a high node and of the BS, km (assumed)")
    ap.add_argument("--max-hops", type=int, default=5)
    ap.add_argument("--void", type=int, default=3, help="enclosed empty patches smaller than this count as networked")
    ap.add_argument("--min-len", type=float, default=500.0, help="metres: twice the turn radius")
    ap.add_argument("--min-width", type=float, default=400.0, help="metres: twice the A2G coverage")
    ap.add_argument("--deep", type=float, default=0.5, help="extra cost of an axis cell at depth 0 over the deepest, trunk search")
    ap.add_argument("--cov", type=float, default=200.0, help="A2G coverage of the UAV, metres")
    ap.add_argument("--relay-hops", type=int, default=3, help="cell hops of ground relay allowed beyond the A2G coverage")
    ap.add_argument("--turn", type=float, default=250.0, help="turn radius of the UAV, metres (50 m/s)")
    ap.add_argument("--size", type=int, default=0, help="cells per cluster aimed at; 0: the cells of 2.08 km2, as p0_ch.py")
    ap.add_argument("--lora-bytes", type=int, default=22200, help="bytes a CH sends in one report window (SF7, 1 %% duty, 1 h)")
    ap.add_argument("--cell-bytes", type=int, default=34, help="bytes reported per cell (phase-0 cell table)")
    ap.add_argument("--w-shape", type=float, default=4.0)
    ap.add_argument("--w-void", type=float, default=2.0)
    ap.add_argument("--w-split", type=float, default=20.0)
    ap.add_argument("--w-bal", type=float, default=1.0)
    ap.add_argument("--w-mid", type=float, default=0.05, help="per km from the CH to the middle of its segment")
    ap.add_argument("--w-hop", type=float, default=0.02, help="per LoRa hop of every CH to the BS")
    ap.add_argument("--bonus", type=float, default=0.05, help="kept small: it moves cuts to good places, not the number of clusters")
    ap.add_argument("--over", type=float, default=1.25, help="a cluster over this x --size is too large (step 8)")
    ap.add_argument("--under", type=float, default=0.5, help="the local repair keeps clusters at least this x --size")
    ap.add_argument("--hull", type=float, default=0.65, help="area over convex hull below this: the cluster wraps an empty area")
    ap.add_argument("--repair", type=int, default=3, help="rounds of local repair")
    ap.add_argument("--slack", type=int, default=2, help="--route passes: side passes this many cells nearer the edge than needed")
    ap.add_argument("--side-passes", type=int, default=1, help="--route passes: 0 keeps the axis through wide pieces (ablation)")
    ap.add_argument("--route", choices=("trunk", "passes", "smooth", "parallel"), default="trunk",
                    help="steps 4-5: trunk with branches and lanes, side passes on a closed route (chatlog 512), the same on the "
                         "smoothed land boundary (p0_smooth.py, chatlog 513), or one main axis on the smoothed map with parallel "
                         "secondary axes (p0_smooth.py, chatlog 514)")
    ap.add_argument("--smooth", type=float, default=1.0, help="--route smooth: Gaussian smoothing of the boundary, in cell spacings")
    ap.add_argument("--grid", type=float, default=0.125, help="--route smooth: pixel size, in cell spacings")
    ap.add_argument("--edge-min", type=float, default=1.0, help="--route parallel: preferred distance of the passes from the smoothed "
                                                                "edge and half their spacing at the end of the flight, times --cov "
                                                                "(chatlog 515-517)")
    ap.add_argument("--min-pass", type=float, default=0.0, help="--route parallel: drop the passes of the way back shorter than this x "
                                                                 "the flight per cluster, their cells left to the bends (chatlog 518)")
    ap.add_argument("--bend", type=int, default=1, help="--route parallel: 0 leaves the cells beyond the lateral offset as they are "
                                                         "instead of bending the nearest pass towards them (ablation)")
    ap.add_argument("--tolerance", type=int, default=0, help="--route smooth: extra relay hops allowed for cells outside the smoothed "
                                                             "land boundary (details the smoothing ignores; reported, no lane)")
    return ap.parse_args(argv)


def main():
    a = args()
    os.makedirs(a.out, exist_ok=True)
    c = run(a.cells_dir, a.map_dir, a.map, a)
    json.dump({str(k): v for k, v in c.steps.items()}, open(f"{a.out}/{a.map}-axis.json", "w"), indent=1)
    if getattr(c, "clusters", None):
        with open(f"{a.out}/{a.map}-axis-clusters.csv", "w") as f:
            f.write("q,r,cluster\n" + "".join(f"{h[0]},{h[1]},{k + 1}\n" for h, k in sorted(c.cluster_of.items())))
        with open(f"{a.out}/{a.map}-axis-ch.csv", "w") as f:
            f.write("cluster,node,q,r,high,parent,hops,load,size\n")
            for k, o in enumerate(c.clusters):
                h = c.nodes[o["ch"]][2]
                f.write(f"{k + 1},{o['ch']},{h[0]},{h[1]},{int(o['ch'] in c.high)},{0 if o['up'] is None else o['up'] + 1},"
                        f"{o['hops']},{o['load']},{len(o['cells'])}\n")
    print(json.dumps({str(k): v for k, v in c.steps.items()}))


if __name__ == "__main__":
    main()
