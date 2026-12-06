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


def run(cells_dir, map_dir, m, a, upto=3):
    c = Ctx(cells_dir, map_dir, m, a)
    for k, f in ((1, step1), (2, step2), (3, step3)):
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
    return ap.parse_args(argv)


def main():
    a = args()
    os.makedirs(a.out, exist_ok=True)
    c = run(a.cells_dir, a.map_dir, a.map, a)
    json.dump({str(k): v for k, v in c.steps.items()}, open(f"{a.out}/{a.map}-axis.json", "w"), indent=1)
    print(json.dumps({str(k): v for k, v in c.steps.items()}))


if __name__ == "__main__":
    main()
