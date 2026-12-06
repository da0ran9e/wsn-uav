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
Writes OUT_DIR/<map>-axis.json (summary per step).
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
    legs, transit = [], 0
    for u, v in zip(o, o[1:]):
        if v in nbrs(u):
            legs.append(([u, v], False))
        else:
            path = trace(cache[u][1], v)[::-1]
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
    c.order, c.legs, c.flight, c.curves = o, legs, flight, curves
    c.pos = {h: k for k, h in enumerate(o)}
    c.steps[5] = dict(productive=len(o), transit_hops=transit, start_hops=first, hops=best, flight_hops=len(flight) - 1,
                      flight_km=round(L / 1000, 2), productive_km=round((len(o) - 1 - sum(1 for _, t in legs if t)) * c.spacing
                                                                         / 1000, 2),
                      transit_km=round(sum(len(p) - 1 for p, t in legs if t) * c.spacing / 1000, 2),
                      corners=corners, tight=tight, turnarounds=turnaround)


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


def run(cells_dir, map_dir, m, a, upto=6):
    c = Ctx(cells_dir, map_dir, m, a)
    for k, f in ((1, step1), (2, step2), (3, step3), (4, step4), (5, step5), (6, step6)):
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
    return ap.parse_args(argv)


def main():
    a = args()
    os.makedirs(a.out, exist_ok=True)
    c = run(a.cells_dir, a.map_dir, a.map, a)
    json.dump({str(k): v for k, v in c.steps.items()}, open(f"{a.out}/{a.map}-axis.json", "w"), indent=1)
    print(json.dumps({str(k): v for k, v in c.steps.items()}))


if __name__ == "__main__":
    main()
