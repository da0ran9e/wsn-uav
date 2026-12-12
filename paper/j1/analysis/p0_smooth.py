"""Smoothed-boundary routes of the axis clustering (chatlog 513-517, REVIEW mục 4.13-4.14), used by p0_axis.py --route smooth and
--route parallel in place of steps 4-5. The passes of --route passes (mục 512) follow the jagged edge of the cell lattice, so the
assumed flight path had many kinks; here the land boundary of the networked area is smoothed first, on a fine raster, and the flight
path is drawn on the smoothed area.

  4s  raster of the networked area (cells and the small voids filled in step 2), pixels of --grid x the cell spacing; the boundary is
      smoothed by a Gaussian blur of --smooth x the cell spacing and a threshold at one half, so teeth and notches of about a cell are
      ignored; every pixel gets its distance to the smoothed boundary. A pass in the middle reaches the cells at the edge up to the
      reach (the lateral offset in cell spacings, plus a half); where the distance exceeds the reach the area is wide: its side passes
      follow the edge of the core (the pixels beyond the reach) widened back to --slack cell spacings nearer the edge than the reach,
      but no nearer than one ring reaching the middle allows, so the edge of the pass region is round; a piece too wide for one ring
      gets inner rings, opened by the turn radius. Narrow parts are covered by the skeleton of the smoothed area (thinning, staircase
      pixels removed), spurs shorter than half a cell dropped, and every dead-end spur dropped whose cells other parts of the route
      reach. The closed walk along the edge of the pass region (Moore tracing on the pixel grid) flies along one side of a wide piece
      and back along the other, out and back along a skeleton line; rings round enclosed holes and the inner rings join it at the
      nearest pixels when they reach cells it does not; cells still beyond reach get a lane, the shortest pixel path inside the area
      to the farthest of them, flown out and back. Every cell must be reached within the lateral offset, in CGW hops, except the
      cells the smoothing left outside the boundary, which may take --tolerance more hops (reported).
  5s  the walk is cut into runs of pixels in one cell; the start and the direction are those with the shortest flight from the BS,
      along the walk to the last cell not seen before, and back to the BS; the productive order keeps the first visit of every cell.
      The flight path, resampled every --grid x the spacing, is smoothed by a moving average over the turn radius; a reversal of more
      than 150 degrees is a turn-around and costs pi x --turn, as in step 5.

--route parallel (chatlog 514-517, REVIEW mục 4.14), on the same raster:
  4a  one main axis, the longest path of the skeleton, smoothed; the smoothed boundary split into the sides left and right of it; the
      main pass pushed to the side whose edge lies nearer the axis, the reach less one cell from that edge where the area is wide, in
      the middle where narrow, its ends kept as far from the edge ahead; the passes of the way back in bands along the other edge, band
      k at 2k+1 times a wished distance that falls along the axis from that of the main pass, where the way back starts, to --edge-min
      x --cov at its end, kept outside the band of the main pass and that far from any edge; where no pass reaches, one more at the
      wished distance from the nearest edge; passes of the way back shorter than --min-pass x the flight of one cluster dropped
      (chatlog 518); the direction of the main pass and the order and ways of the others give the shortest flight; cells beyond the
      lateral offset in CGW hops bend the nearest pass towards them (bend_to_cover).
  5a  BS, main pass, the passes of the way back in order, BS; smoothed as in 5s; productive order of the cells.
"""
import collections, math

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from p0_ch import centre

N8 = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]   # (di, dj) in turning order; i along y, j along x
SQ3 = math.sqrt(3)


def cells_of(c, X, Y):
    """Axial cell of every pixel centre (pointy-top lattice of p0_ch.centre), by cube rounding."""
    XX, YY = np.meshgrid(X, Y)
    rf = YY / (1.5 * c.R)
    qf = XX / (SQ3 * c.R) - rf / 2
    yf = -qf - rf
    rq, rr, ry = np.round(qf), np.round(rf), np.round(yf)
    dq, dr, dy = abs(rq - qf), abs(rr - rf), abs(ry - yf)
    fq = (dq > dy) & (dq > dr)
    fr = ~fq & ~(dy > dr)
    rq[fq] = -ry[fq] - rr[fq]
    rr[fr] = -rq[fr] - ry[fr]
    return rq.astype(int), rr.astype(int)


def thin(img):
    """Zhang-Suen thinning of a boolean image to lines one pixel wide (8-connected)."""
    im = img.astype(np.uint8).copy()
    while True:
        changed = False
        for step in (0, 1):
            P = np.pad(im, 1)
            p2, p3, p4, p5 = P[2:, 1:-1], P[2:, 2:], P[1:-1, 2:], P[:-2, 2:]
            p6, p7, p8, p9 = P[:-2, 1:-1], P[:-2, :-2], P[1:-1, :-2], P[2:, :-2]
            ring = [p2, p3, p4, p5, p6, p7, p8, p9, p2]
            B = sum(x.astype(int) for x in ring[:8])
            A = sum(((ring[k] == 0) & (ring[k + 1] == 1)).astype(int) for k in range(8))
            c1, c2 = (p2 * p4 * p6, p4 * p6 * p8) if step == 0 else (p2 * p4 * p8, p2 * p6 * p8)
            m = (im == 1) & (B >= 2) & (B <= 6) & (A == 1) & (c1 == 0) & (c2 == 0)
            if m.any():
                im[m] = 0
                changed = True
        if not changed:
            return im.astype(bool)


def moore8(U, s, k0, cap=10 ** 7):
    """Closed walk along one boundary of the pixel set U (8-neighbour), from pixel s whose neighbour in direction k0 is outside U,
    on the side of that neighbour: Moore-neighbour tracing, stopping when the first move comes again."""
    def move(p, k):
        for t in range(1, 9):
            j = (k + t) % 8
            q = (p[0] + N8[j][0], p[1] + N8[j][1])
            if q in U:
                b = (p[0] + N8[j - 1][0], p[1] + N8[j - 1][1])
                return q, N8.index((b[0] - q[0], b[1] - q[1]))
        return None
    first = move(s, k0)
    if first is None:
        return [s]
    st, out = first, []
    for _ in range(cap):
        out.append(st[0])
        st = move(*st)
        if st == first:
            return [s] + out[:-1] if out[-1] == s else out
    raise RuntimeError("boundary walk did not close")


def nb8(p, P):
    return [(p[0] + d[0], p[1] + d[1]) for d in N8 if (p[0] + d[0], p[1] + d[1]) in P]


def area_raster(c):
    """Raster of the networked area (cells and filled small voids) and its boundary smoothed by a Gaussian blur of --smooth cell
    spacings and a threshold at one half; pieces smaller than a cell dropped; distance of every pixel to the smoothed boundary."""
    a = c.a
    g = a.grid * c.spacing
    pts = np.array([centre(h, c.R) for h in c.area])
    lo, hi = pts.min(0) - 3 * c.spacing, pts.max(0) + 3 * c.spacing
    X = lo[0] + g * np.arange(int(math.ceil((hi[0] - lo[0]) / g)) + 1)
    Y = lo[1] + g * np.arange(int(math.ceil((hi[1] - lo[1]) / g)) + 1)
    CQ, CR = cells_of(c, X, Y)
    key = lambda q, r: (q + 20000) * 40000 + (r + 20000)  # noqa: E731
    M = np.isin(key(CQ, CR), [key(*h) for h in c.area])
    Ms = ndimage.gaussian_filter(M.astype(float), a.smooth * c.spacing / g) >= 0.5 if a.smooth > 0 else M.copy()
    lab, n = ndimage.label(Ms, structure=np.ones((3, 3)))
    if n > 1:                                      # keep the pieces holding a cell's worth of pixels at least
        size = ndimage.sum(Ms, lab, range(1, n + 1))
        Ms &= np.isin(lab, [k + 1 for k in range(n) if size[k] * g * g >= 1.5 * SQ3 * c.R ** 2])
    D = ndimage.distance_transform_edt(Ms) * g
    return dict(X=X, Y=Y, g=g, CQ=CQ, CR=CR, M=M, Ms=Ms, D=D)


def skeleton(Ms):
    """Skeleton of a boolean image: Zhang-Suen thinning, then staircase pixels whose neighbours touch each other dropped, so
    the lines are one pixel wide."""
    import p0_axis as A
    sk = {tuple(p) for p in np.argwhere(thin(Ms))}
    while True:
        drop = []
        for p in sorted(sk):
            nb = nb8(p, sk)
            if len(nb) >= 2 and len(A.groups_on(set(nb), lambda q: [x for x in nb8(q, set(nb))])) == 1:
                drop.append(p)
                sk.discard(p)
        if not drop:
            return sk


def disc(r):
    k = int(math.ceil(r))
    y, x = np.ogrid[-k:k + 1, -k:k + 1]
    return x * x + y * y <= r * r


def step4s(c):
    """Smoothed area, pass region and closed walk on the pixel grid."""
    import p0_axis as A
    a = c.a
    om = c.offmax = a.relay_hops + int(a.cov // c.spacing)
    reach = (om + 0.5) * c.spacing                 # a pass this far from the edge still reaches the cells at the edge
    net = set(c.cells)
    Rs0 = area_raster(c)
    X, Y, g, CQ, CR, M, Ms, D = (Rs0[k] for k in ("X", "Y", "g", "CQ", "CR", "M", "Ms", "D"))
    cell_at = lambda p: (int(CQ[p]), int(CR[p]))  # noqa: E731
    px = lambda h: (int(round((centre(h, c.R)[1] - Y[0]) / g)), int(round((centre(h, c.R)[0] - X[0]) / g)))  # noqa: E731
    lim = {h: om if Ms[px(h)] else om + a.tolerance for h in net}   # cells the smoothing left out may take --tolerance more hops
    # wide pieces: core beyond the reach, widened back towards the edge; rings
    core_lab, ncore = ndimage.label(D > reach, structure=np.ones((3, 3)))
    W = np.zeros_like(Ms)
    wides, inner_regions = [], []
    for k in range(1, ncore + 1):
        ck = core_lab == k
        Dmax = float(D[ck].max())
        p = max(g, reach - a.slack * c.spacing)
        if Dmax <= 2 * reach:
            p = max(p, Dmax - reach)
        rings = [p]
        while rings[-1] + reach < Dmax:
            rings.append(min(rings[-1] + 2 * reach, Dmax - reach))
        W |= (ndimage.distance_transform_edt(~ck) * g <= reach - p) & Ms
        for q in rings[1:]:                       # inner ring region, opened by the turn radius (smaller when it would vanish)
            rho = min(a.turn, max(g, (Dmax - q) / 2))
            Iq = ndimage.binary_dilation((D >= q + rho) & ck, disc(rho / g)) & Ms
            if Iq.any():
                inner_regions.append(Iq)
        wides.append(dict(Dmax=round(Dmax), rings=[round(x) for x in rings], pixels=int(ck.sum())))
    # skeleton of the smoothed area for the narrow parts, spurs pruned
    sk = skeleton(Ms)

    def spurs(P, cand):
        """Dead-end runs of the pixel set P starting at a pixel of cand: (pixels from the end inwards, the pixel where the run
        meets the rest, or None for a piece that is one line)."""
        out = []
        for e in sorted(p for p in cand if p in P and len(nb8(p, P)) == 1):
            run, prev, cur = [e], None, e
            while True:
                nx = [q for q in nb8(cur, P) if q != prev and q not in run]
                if len(nx) != 1 or len(nb8(nx[0], P)) >= 3:
                    out.append((run, nx[0] if len(nx) == 1 else None))
                    break
                prev, cur = cur, nx[0]
                run.append(cur)
        return out
    pruned = 0
    while True:                                    # spurs shorter than half a cell or inside a wide piece are noise
        cut = [run for run, j in spurs(sk, sk) if j is not None and (len(run) * g < c.spacing / 2 or all(W[p] for p in run))]
        if not cut:
            break
        for run in cut:
            sk -= set(run)
            pruned += len(run)
    U = {tuple(p) for p in np.argwhere(W)} | sk
    # join pieces of the region that the smoothing or the core cut apart, by the shortest pixel path inside the area
    Ug = np.zeros_like(Ms)
    for p in U:
        Ug[p] = True
    ul, un = ndimage.label(Ug, structure=np.ones((3, 3)))
    bridges = 0
    while un > 1:
        main = np.argmax(ndimage.sum(Ug, ul, range(1, un + 1))) + 1
        src = {tuple(p) for p in np.argwhere(ul == main)}
        path = pixel_path(M | Ms, src, {tuple(p) for p in np.argwhere((ul != main) & Ug)})
        if path is None:
            break
        U |= set(path)
        bridges += 1
        for p in path:
            Ug[p] = True
        ul, un = ndimage.label(Ug, structure=np.ones((3, 3)))
    balls = {}

    def ball(h):
        """Networked cells a route cell h reaches within their limit, in CGW hops."""
        if h not in balls:
            d = {h: 0} if h in net else {}
            todo = collections.deque(d)
            while todo:
                x = todo.popleft()
                if d[x] < om + a.tolerance:
                    for y in c.adj[x]:
                        if y not in d:
                            d[y] = d[x] + 1
                            todo.append(y)
            balls[h] = {x for x, k in d.items() if k <= lim[x]}
        return balls[h]

    def edge_px(P):
        return {p for p in P if any((p[0] + d[0], p[1] + d[1]) not in P for d in N8)}

    def cells_on(px):
        return {cell_at(p) for p in px if cell_at(p) in c.area}
    peeled = 0
    route = edge_px(U)
    rcells = collections.Counter(cell_at(p) for p in route if cell_at(p) in c.area)   # route pixels in every route cell
    cnt = collections.Counter(x for h in rcells for x in ball(h))
    while True:                                    # drop skeleton spurs whose cells other parts of the route reach as well
        done = True
        for run, j in sorted(spurs(U, sk), key=lambda t: len(t[0])):
            if j is None or W[run[0]]:
                continue
            per = collections.Counter(cell_at(p) for p in run if cell_at(p) in c.area)
            own = [h for h in per if rcells[h] == per[h]]
            lost = collections.Counter(x for h in own for x in ball(h))
            if all(cnt[x] > lost[x] for x in lost):
                U -= set(run)
                route -= set(run)
                rcells.subtract(per)
                cnt.subtract(lost)
                peeled += len(run)
                done = False
                break
        if done:
            break
    s0 = min(U, key=lambda p: (p[1], p[0]))
    walk = moore8(U, s0, N8.index((0, -1)))

    def splice(walk, Q):
        """walk with the closed walk Q joined at the nearest pair of pixels, or None when Q reaches no cell the walk misses."""
        off = A.bfs(sorted(h for h in cells_on(walk) if h in net), lambda h: c.adj[h])[0]
        if all(off.get(x, math.inf) <= lim[x] for h in cells_on(Q) for x in ball(h)):
            return None
        tree = cKDTree(np.array(walk))
        dist, idx = tree.query(np.array(Q))
        j = int(np.argmin(dist))
        i = int(idx[j])
        return walk[:i + 1] + Q[j:] + Q[:j] + [Q[j]] + walk[i:]
    # rings round enclosed holes of the region, then the inner rings
    Ug = np.zeros_like(Ms)
    for p in U:
        Ug[p] = True
    bg, nbg = ndimage.label(~Ug)
    border = set(np.unique(np.concatenate([bg[0], bg[-1], bg[:, 0], bg[:, -1]])))
    hole_rings = []
    for k in range(1, nbg + 1):
        if k in border:
            continue
        hole = bg == k
        rim = [p for p in map(tuple, np.argwhere(ndimage.binary_dilation(hole) & Ug))]
        s2 = min(rim)
        k2 = next(t for t, d in enumerate(N8) if hole[s2[0] + d[0], s2[1] + d[1]])
        nw = splice(walk, moore8(U, s2, k2))
        if nw is not None:
            walk = nw
            hole_rings.append(len(rim))
    inner = []
    for Iq in inner_regions:
        il, inn = ndimage.label(Iq, structure=np.ones((3, 3)))
        for k in range(1, inn + 1):
            P = {tuple(p) for p in np.argwhere(il == k)}
            nw = splice(walk, moore8(P, min(P, key=lambda p: (p[1], p[0])), N8.index((0, -1))))
            if nw is not None:
                walk = nw
                inner.append(len(P))
    off_before = A.bfs(sorted(h for h in cells_on(walk) if h in net), lambda h: c.adj[h])[0]
    lanes = []
    while len(lanes) < 20:                         # cells still beyond the lateral offset: a lane out and back
        off = A.bfs(sorted(h for h in cells_on(walk) if h in net), lambda h: c.adj[h])[0]
        beyond = {h for h in net if off.get(h, math.inf) > lim[h]}
        if not beyond:
            break
        piece = max(A.groups_on(beyond, lambda h: [x for x in c.adj[h] if x in beyond]), key=lambda s: (len(s), min(s)))
        far = max(piece, key=lambda h: (off[h], h))
        tgt = {tuple(p) for p in np.argwhere((CQ == far[0]) & (CR == far[1]) & M)}
        path = pixel_path(M | Ms, set(walk), tgt)
        if path is None:
            break
        i = walk.index(path[0])
        walk = walk[:i + 1] + path[1:] + path[-2:0:-1] + walk[i:]
        lanes.append(len(path))
    net_off = A.bfs(sorted(h for h in cells_on(walk) if h in net), lambda h: c.adj[h])[0]
    c.raster = dict(X=X, Y=Y, g=g, CQ=CQ, CR=CR, M=M, Ms=Ms, D=D, W=W, sk=sk, U=U, reach=reach)
    c.walk, c.off_before, c.off = walk, off_before, net_off
    c.full = cells_on(walk)
    c.steps[4] = dict(route="smooth", offmax=om, reach_m=round(reach), grid_m=round(g, 1), smooth_m=round(a.smooth * c.spacing),
                      wide=len(wides), wide_pieces=wides, skeleton_pruned=pruned, peeled=peeled, bridges=bridges,
                      walk=len(walk), hole_rings=hole_rings, inner_rings=inner,
                      beyond_before=sum(off_before.get(h, math.inf) > lim[h] for h in net), lanes=len(lanes),
                      beyond_offset=sum(om < net_off.get(h, math.inf) for h in net),
                      max_offset=max(net_off.get(h, -1) for h in net),
                      outside_smoothed=sum(1 for h in net if not Ms[px(h)]))


def pixel_path(free, src, dst):
    """Shortest 8-neighbour pixel path inside the boolean image free from the set src to the set dst (searched from dst)."""
    par = {p: None for p in dst}
    todo = collections.deque(dst)
    hit = None
    while todo:
        p = todo.popleft()
        if p in src:
            hit = p
            break
        for d in N8:
            q = (p[0] + d[0], p[1] + d[1])
            if q not in par and 0 <= q[0] < free.shape[0] and 0 <= q[1] < free.shape[1] and (free[q] or q in src):
                par[q] = p
                todo.append(q)
    if hit is None:
        return None
    out = [hit]
    while par[out[-1]] is not None:
        out.append(par[out[-1]])
    return out                                      # from the source pixel to a pixel of dst


def kinks(pts, turn, h=25.0):
    """Turning of a polyline: total turning in degrees per km, the sharp turns (runs of steps bending tighter than the turn radius)
    and the reversals (more than 150 degrees within twice the turn radius)."""
    pts = resample(np.asarray(pts, float), h)
    if len(pts) < 3:
        return dict(turn_deg_per_km=0.0, sharp=0, reversals=0)
    v = np.diff(pts, axis=0)
    th = np.arctan2(v[:, 1], v[:, 0])
    dth = (np.diff(th) + np.pi) % (2 * np.pi) - np.pi
    L = len(v) * h / 1000
    sharp = np.abs(dth) > h / turn
    runs = int(np.sum(sharp[1:] & ~sharp[:-1]) + sharp[0])
    w = max(1, int(round(2 * turn / h)))
    rev, k = 0, 0
    while k + w < len(th):
        dd = abs((th[k + w] - th[k] + np.pi) % (2 * np.pi) - np.pi)
        if dd > math.radians(150):
            rev += 1
            k += w
        else:
            k += 1
    return dict(turn_deg_per_km=round(float(np.degrees(np.abs(dth)).sum() / max(L, 1e-9)), 1), sharp=runs, reversals=rev)


def resample(pts, h):
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    keep = np.concatenate([[True], seg > 1e-9])
    pts = pts[keep]
    if len(pts) < 2:
        return pts
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    t = np.arange(0, s[-1] + 1e-9, h)
    return np.column_stack([np.interp(t, s, pts[:, 0]), np.interp(t, s, pts[:, 1])])


def step5s(c):
    """Start and direction of the closed walk, productive order, smoothed flight path."""
    a, Rs = c.a, c.raster
    X, Y, g = Rs["X"], Rs["Y"], Rs["g"]
    best = None
    for rev in (False, True):
        walk = c.walk[::-1] if rev else c.walk
        xy = np.array([(X[j], Y[i]) for i, j in walk])
        cid = [(int(Rs["CQ"][p]), int(Rs["CR"][p])) for p in walk]
        n = len(walk)
        seg = np.linalg.norm(np.roll(xy, -1, axis=0) - xy, axis=1)       # pixel k to k+1, the last back to the first
        cum = np.concatenate([[0], np.cumsum(seg)])                       # cum[k]: walk length from pixel 0 to pixel k
        runs = [k for k in range(n) if k == 0 or cid[k] != cid[k - 1]]    # first pixel of every run
        nr = len(runs)
        rc = [cid[k] if cid[k] in c.area else None for k in runs]
        occ = collections.defaultdict(list)
        for r, h in enumerate(rc):
            if h is not None:
                occ[h].append(r)
        ar = np.arange(nr)
        reach_end = np.zeros(nr, int)                                     # runs from a start to the last cell not seen before
        for P in occ.values():
            P = np.array(P)
            ix = np.searchsorted(P, ar)
            nxt = np.where(ix < len(P), P[np.minimum(ix, len(P) - 1)], P[0] + nr)
            reach_end = np.maximum(reach_end, nxt - ar)
        bsd = np.linalg.norm(xy - c.bs, axis=1)
        for s in range(nr):
            e = s + int(reach_end[s])                                     # run index of the last new cell (unwrapped)
            k0 = runs[s]
            k1 = runs[(e + 1) % nr] - 1 if e + 1 < s + nr else runs[s] - 1  # last pixel of run e
            k1 %= n
            L = (cum[k1] - cum[k0]) if k1 >= k0 else (cum[n] - cum[k0] + cum[k1])
            cost = bsd[k0] + L + bsd[k1]
            if best is None or (round(cost, 3), rev, s) < best[0]:
                best = ((round(cost, 3), rev, s), walk, xy, cid, k0, k1)
    (_, rev, s), walk, xy, cid, k0, k1 = best
    n = len(walk)
    idx = [(k0 + t) % n for t in range((k1 - k0) % n + 1)]
    path, cells = xy[idx], [cid[k] for k in idx]
    seen, order, at, prod = set(), [], [], []
    run_prod, prev = False, None
    s_along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    bs_in, bs_out = float(np.linalg.norm(path[0] - c.bs)), float(np.linalg.norm(path[-1] - c.bs))
    for t, h in enumerate(cells):
        if h != prev:
            run_prod = h in c.area and h not in seen
            if run_prod:
                seen.add(h)
                order.append(h)
                at.append(bs_in + s_along[t])
            prev = h
        prod.append(run_prod)
    # smoothed flight: resample, moving average over the turn radius, keep the class of every resampled point
    h = g
    tq = np.arange(0, s_along[-1] + 1e-9, h)
    px = np.column_stack([np.interp(tq, s_along, path[:, 0]), np.interp(tq, s_along, path[:, 1])])
    cls = np.array(prod)[np.minimum(np.searchsorted(s_along, tq, side="right") - 1, len(prod) - 1)]
    w = max(1, int(round(a.turn / h)))
    kern = np.ones(2 * w + 1) / (2 * w + 1)
    pad = np.vstack([np.repeat(px[:1], w, 0), px, np.repeat(px[-1:], w, 0)])
    sm = np.column_stack([np.convolve(pad[:, 0], kern, "valid"), np.convolve(pad[:, 1], kern, "valid")])
    curves, k = [], 0
    while k < len(sm):
        e = k
        while e + 1 < len(sm) and cls[e + 1] == cls[k]:
            e += 1
        curves.append((sm[k:min(e + 2, len(sm))], not cls[k]))
        k = e + 1
    kk = kinks(sm, a.turn)
    length = float(np.linalg.norm(np.diff(sm, axis=0), axis=1).sum())
    L = length + kk["reversals"] * math.pi * a.turn
    c.order, c.pos, c.at_m, c.curves = order, {x: i for i, x in enumerate(order)}, at, curves
    c.legs = []
    c.bs_legs = (bs_in, bs_out)
    c.route_xy = sm
    prod_km = sum(float(np.linalg.norm(np.diff(cu, axis=0), axis=1).sum()) for cu, tr in curves if not tr) / 1000
    c.steps[5] = dict(productive=len(order), flight_km=round(L / 1000, 2), productive_km=round(prod_km, 2),
                      transit_km=round(length / 1000 - prod_km, 2), turnarounds=kk["reversals"], sharp=kk["sharp"],
                      turn_deg_per_km=kk["turn_deg_per_km"], bs_in_km=round(bs_in / 1000, 2), bs_out_km=round(bs_out / 1000, 2),
                      reversed=rev, start=s)


# ---- chatlog 514: one main axis on the smoothed map, pushed to one side where wide, parallel secondary axes ----

def longest_path(sk, start):
    """Longest path in a pixel skeleton by the double sweep (diagonal steps count sqrt 2), from the pixel nearest start, inside the
    largest piece of the skeleton; returned from end A to end B."""
    import heapq
    import p0_axis as A
    piece = max(A.groups_on(sk, lambda p: nb8(p, sk)), key=len)

    def sweep(src):
        dist, par, heap = {src: 0.0}, {src: None}, [(0.0, src)]
        while heap:
            d, p = heapq.heappop(heap)
            if d > dist[p]:
                continue
            for q in nb8(p, piece):
                v = d + (1.0 if q[0] == p[0] or q[1] == p[1] else math.sqrt(2))
                if v < dist.get(q, math.inf) - 1e-9:
                    dist[q], par[q] = v, p
                    heapq.heappush(heap, (v, q))
        return max(dist, key=lambda p: (dist[p], p)), par
    s0 = min(piece, key=lambda p: ((p[0] - start[0]) ** 2 + (p[1] - start[1]) ** 2, p))
    a_end, _ = sweep(s0)
    b_end, par = sweep(a_end)
    path = [b_end]
    while par[path[-1]] is not None:
        path.append(par[path[-1]])
    return path[::-1]


def smooth_line(xy, h, w):
    """Polyline resampled every h and averaged over a window of half-width w (ends kept)."""
    pts = resample(np.asarray(xy, float), h)
    k = max(1, int(round(w / h)))
    if len(pts) < 3:
        return pts
    pad = np.vstack([np.repeat(pts[:1], k, 0), pts, np.repeat(pts[-1:], k, 0)])
    ker = np.ones(2 * k + 1) / (2 * k + 1)
    return np.column_stack([np.convolve(pad[:, 0], ker, "valid"), np.convolve(pad[:, 1], ker, "valid")])


def level_lines(X, Y, Z, level, mask):
    """Level lines of the field Z at level, inside mask, as polylines in metres."""
    import contourpy
    z = np.where(mask, Z, np.nan)
    return [np.asarray(l, float) for l in contourpy.contour_generator(X, Y, z).lines(level) if len(l) >= 2]


def raster_px(Rs, xy):
    """Pixel (row, column) of points in metres, clipped to the raster."""
    i = np.clip(np.round((xy[:, 1] - Rs["Y"][0]) / Rs["g"]).astype(int), 0, len(Rs["Y"]) - 1)
    j = np.clip(np.round((xy[:, 0] - Rs["X"][0]) / Rs["g"]).astype(int), 0, len(Rs["X"]) - 1)
    return i, j


def dist_to(Rs, lines):
    """Distance in metres from every pixel to the nearest point of the polylines."""
    m = np.zeros_like(Rs["Ms"])
    for l in lines:
        i, j = raster_px(Rs, resample(l, Rs["g"] / 2))
        m[i, j] = True
    return ndimage.distance_transform_edt(~m) * Rs["g"] if m.any() else np.full(m.shape, np.inf)


def runs_of(line, keep, min_len, gap=0.0):
    """Pieces of a polyline where keep holds, each at least min_len long; holes in keep shorter than gap are bridged."""
    keep = np.array(keep, bool)
    if gap > 0 and len(line) > 1:
        step = float(np.median(np.linalg.norm(np.diff(line, axis=0), axis=1))) or 1.0
        n = int(gap / step)
        k = 0
        while k < len(keep):                       # a short run of False between two True runs becomes True
            if keep[k]:
                k += 1
                continue
            e = k
            while e < len(keep) and not keep[e]:
                e += 1
            if 0 < k and e < len(keep) and e - k <= n:
                keep[k:e] = True
            k = e
    out, k = [], 0
    while k < len(line):
        if not keep[k]:
            k += 1
            continue
        e = k
        while e + 1 < len(line) and keep[e + 1]:
            e += 1
        seg = line[k:e + 1]
        if len(seg) >= 2 and np.linalg.norm(np.diff(seg, axis=0), axis=1).sum() >= min_len:
            out.append(seg)
        k = e + 1
    return out


def order_passes(start, segs, home):
    """Order and direction of the segments flown from start that make the links between them and the leg to home shortest: all
    orders up to 7 segments, else nearest next. Returns the length of the links and the leg home, and the oriented segments."""
    import itertools
    if not segs:
        return float(np.linalg.norm(start - home)), []
    ends = [(s_[0], s_[-1]) for s_ in segs]

    def walk(perm):
        pos, tot, out = start, 0.0, []
        for k in perm:
            a0, a1 = ends[k]
            if np.linalg.norm(pos - a0) <= np.linalg.norm(pos - a1):
                tot += float(np.linalg.norm(pos - a0)); pos = a1; out.append(segs[k])
            else:
                tot += float(np.linalg.norm(pos - a1)); pos = a0; out.append(segs[k][::-1])
        return tot + float(np.linalg.norm(pos - home)), out
    if len(segs) <= 7:
        return min((walk(p) for p in itertools.permutations(range(len(segs)))), key=lambda t: t[0])
    left, perm, pos = set(range(len(segs))), [], start
    while left:
        k = min(left, key=lambda k: min(np.linalg.norm(pos - ends[k][0]), np.linalg.norm(pos - ends[k][1])))
        perm.append(k)
        left.discard(k)
        pos = ends[k][1] if np.linalg.norm(pos - ends[k][0]) <= np.linalg.norm(pos - ends[k][1]) else ends[k][0]
    return walk(perm)


def point_cells(c, xy):
    """Axial cell of every point (cube rounding, as cells_of)."""
    rf = xy[:, 1] / (1.5 * c.R)
    qf = xy[:, 0] / (SQ3 * c.R) - rf / 2
    yf = -qf - rf
    rq, rr, ry = np.round(qf), np.round(rf), np.round(yf)
    dq, dr, dy = abs(rq - qf), abs(rr - rf), abs(ry - yf)
    fq = (dq > dy) & (dq > dr)
    fr = ~fq & ~(dy > dr)
    rq[fq] = -ry[fq] - rr[fq]
    rr[fr] = -rq[fr] - ry[fr]
    return list(zip(rq.astype(int).tolist(), rr.astype(int).tolist()))


def clip_ahead(line, Rs, dist, w):
    """Cut a polyline back at both ends until the smoothed boundary straight ahead of each end, along the direction of the last
    w metres, lies at least dist away: the ends of a pass keep the same distance from the edge as its sides (chatlog 516)."""
    g = Rs["g"]
    m = max(1, int(round(w / g)))

    def ahead(p, t):
        r = 0.0
        while r < dist:
            r += g
            i, j = raster_px(Rs, (p + r * t)[None])
            if not Rs["Ms"][i[0], j[0]]:
                break
        return r

    for _ in range(2):
        line = line[::-1]
        while len(line) > m + 1:
            t = line[-1] - line[-1 - m]
            n = np.linalg.norm(t)
            if n > 0 and ahead(line[-1], t / n) >= dist:
                break
            line = line[:-1]
    return line


def bend_to_cover(c, pieces, om, Rs, floor):
    """Coverage before the wished distance (chatlog 517): a cell more than om relay hops from the route pulls the nearest pass
    towards it by a smooth bump (a raised cosine whose bend is four times wider than the turn radius at least) until its centre lies
    (om - 1/2) cell spacings from the pass, or half a cell nearer than now, the pass keeping floor at least from the smoothed edge.
    Up to five rounds; with --bend 0 none. Returns the passes, the number of bumps, and the route cells with the hops of every
    cell."""
    import p0_axis as A
    a, g, net = c.a, Rs["g"], set(c.cells)
    r_cov = (om - 0.5) * c.spacing

    def cover(ps):
        rc = {h for p in ps for h in point_cells(c, p) if h in c.area}
        return rc, A.bfs(sorted(h for h in rc if h in net), lambda h: c.adj[h])[0]
    rc, off = cover(pieces)
    bumps = 0
    for _ in range(5 if a.bend else 0):
        far = sorted(h for h in net if off.get(h, math.inf) > om)
        if not far:
            break
        allp = np.vstack(pieces)
        owner = np.concatenate([[k] * len(p) for k, p in enumerate(pieces)])
        first = np.concatenate([[0], np.cumsum([len(p) for p in pieces])[:-1]])
        dist, idx = cKDTree(allp).query(np.array([centre(h, c.R) for h in far]))
        want = {}                                  # (piece, point) -> pull wanted, in metres, along a unit vector
        for h, dd, ii in zip(far, dist, idx):
            k, i = int(owner[ii]), int(ii - first[owner[ii]])
            u = (np.array(centre(h, c.R)) - allp[ii]) / max(dd, 1e-9)
            pull = dd - min(r_cov, dd - 0.5 * c.spacing)
            if pull > want.get((k, i), (0, None))[0]:
                want[(k, i)] = (pull, u)
        moved = False
        for (k, i), (pull, u) in sorted(want.items()):
            p = pieces[k]
            arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
            for _ in range(6):                     # smaller pulls when the pass would come nearer the edge than floor
                W = max(3 * c.spacing, 2 * a.turn, 2 * math.sqrt(pull * math.pi ** 2 * a.turn / 2))
                f = np.where(np.abs(arc - arc[i]) < W, 0.5 * (1 + np.cos(math.pi * (arc - arc[i]) / W)), 0.0)
                q = p + pull * f[:, None] * u
                ii, jj = raster_px(Rs, q)
                ok = Rs["Ms"][ii, jj] & (Rs["D"][ii, jj] >= floor - g)
                if ok[f > 0].all() or pull < g:
                    break
                pull *= 0.6
            if pull >= g and ok[f > 0].all():
                pieces[k] = q
                bumps += 1
                moved = True
        if not moved:
            break
        rc, off = cover(pieces)
    return pieces, bumps, (rc, off)


def step4a(c):
    """Main axis, the main pass pushed to one side where the area is wide, and the parallel secondary passes (chatlog 514), at a
    preferred distance from the edge and from each other (chatlog 515-517): every pass sweeps a band of half that distance on either
    side, so it runs that far from the edge and twice that far from the next pass. The main pass, flown first, takes the largest
    distance that still covers its edge with a cell to spare; the passes flown on the way back take a distance that falls little by
    little to --edge-min times the UAV coverage at the end. The ends of the passes keep the same distance. The distances are wishes:
    where the area is too narrow the pass runs in the middle, and cells no pass reaches get one more pass whatever its distance."""
    import p0_axis as A
    a = c.a
    om = c.offmax = a.relay_hops + int(a.cov // c.spacing)
    reach = (om + 0.5) * c.spacing                 # a pass reaches the cells this far on either side
    dmax = reach - c.spacing                       # from the edge, one cell to spare: the distance of the main pass
    dmin = min(dmax, a.edge_min * a.cov)           # the distance at the end of the way back, the UAV coverage by default
    net = set(c.cells)
    Rs = area_raster(c)
    X, Y, g, Ms = Rs["X"], Rs["Y"], Rs["g"], Rs["Ms"]
    seglen = lambda l: float(np.linalg.norm(np.diff(l, axis=0), axis=1).sum())  # noqa: E731
    # 1. main axis: the longest path of the skeleton of the smoothed area, smoothed over the turn radius
    sk = skeleton(Ms)
    path = longest_path(sk, ((c.bs[1] - Y[0]) / g, (c.bs[0] - X[0]) / g))
    axis = smooth_line(np.array([(X[j], Y[i]) for i, j in path]), g, a.turn)
    T = np.gradient(axis, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    tree = cKDTree(axis)
    # 2. the two sides of the smoothed boundary, left and right of the axis
    edge = Ms & ~ndimage.binary_erosion(Ms)
    bp = np.argwhere(edge)
    bxy = np.column_stack([X[bp[:, 1]], Y[bp[:, 0]]])
    _, bi = tree.query(bxy)
    v = bxy - axis[bi]
    left = (T[bi, 0] * v[:, 1] - T[bi, 1] * v[:, 0]) >= 0
    Dside = {}
    for s_, sel in ((1, left), (-1, ~left)):
        m = np.zeros_like(Ms)
        m[bp[sel, 0], bp[sel, 1]] = True
        Dside[s_] = ndimage.distance_transform_edt(~m) * g
    # place of every pixel along the axis, 0 at end A and 1 at end B (the nearest axis point)
    s_ax = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(axis, axis=0), axis=1))])
    pi, pj = np.nonzero(Ms)
    S = np.zeros(Ms.shape)
    S[pi, pj] = (s_ax / s_ax[-1])[tree.query(np.column_stack([X[pj], Y[pi]]))[1]]
    half_cell = 0.5 * 1.5 * SQ3 * c.R ** 2

    def main_pass(L):
        DL, DR = Dside[L], Dside[-L]
        w = DL + DR                                # local width of the area across the axis
        lines = level_lines(X, Y, DL - np.minimum(w / 2, dmax), 0.0, Ms)    # the middle where narrow, dmax from edge L where wide
        if not lines:
            return None
        main = smooth_line(max(lines, key=seglen), g, a.turn)   # no bend tighter than the turn radius allows
        main = clip_ahead(main, Rs, dmax, a.turn)
        if len(main) < 2:
            return None
        if tree.query(main[-1])[1] < tree.query(main[0])[1]:
            main = main[::-1]                      # along the axis from end A to end B
        return main

    def secondaries(main, L, back):
        """Passes flown on the way back, in bands along the other edge; back is 0 where the main pass ends (the way back starts
        there) and 1 where it starts."""
        DL, DR = Dside[L], Dside[-L]
        delta = dmax - (dmax - dmin) * back        # half-width of the band of a pass: dmax where the way back starts, dmin at its end
        dmain = np.minimum((DL + DR) / 2, dmax)    # half-width of the band of the main pass
        secs = []
        for k in range(12):                        # band k runs (2k+1) delta from the other edge, where the band of the main pass
            new = []                               # leaves at least half of it, and delta at least from any edge
            for l in level_lines(X, Y, DR - (2 * k + 1) * delta, 0.0, Ms):
                i, j = raster_px(Rs, l)
                keep = (DL[i, j] >= 2 * dmain[i, j]) & (Rs["D"][i, j] >= delta[i, j] - g)
                new += [smooth_line(q, g, a.turn) for q in runs_of(l, keep, c.spacing, gap=c.spacing)]
            if not new:
                break
            secs += new
        for k in range(3):                         # coverage comes first: where no pass reaches, a pass at the wished distance
            U = Ms & (dist_to(Rs, [main] + secs) > reach)   # from the nearest edge, or the middle line of a strip inside
            if U.sum() * g * g < half_cell:
                break
            new = []
            du = ndimage.distance_transform_edt(~U) * g
            for l in level_lines(X, Y, Rs["D"] - delta, 0.0, Ms):
                i, j = raster_px(Rs, l)
                new += [smooth_line(q, g, a.turn) for q in runs_of(l, du[i, j] <= 0.9 * reach, c.spacing, gap=c.spacing)]
            if new:
                secs += new
                continue
            ul, un = ndimage.label(U & (Rs["D"] >= delta), structure=np.ones((3, 3)))
            for q in range(1, un + 1):
                Uq = ul == q
                if Uq.sum() * g * g < 2 * half_cell:  # less than a cell left: the cells there are reported, not flown to
                    continue
                sq = skeleton(Uq)
                if len(sq) < 2:
                    continue
                pq = longest_path(sq, tuple(np.argwhere(Uq)[0]))
                if len(pq) * g >= c.spacing:
                    new.append(smooth_line(np.array([(X[j], Y[i]) for i, j in pq]), g, a.turn))
            if not new:
                break
            secs += new
        if a.min_pass > 0:                         # a pass shorter than the flight of one cluster cannot hold a cluster (chatlog 518):
            k_est = len(net) / max(1, a.size or round(2.08e6 / (1.5 * SQ3 * c.R ** 2)))   # dropped, its cells left to the bends
            per = (seglen(main) + sum(seglen(p) for p in secs)) / max(1.0, k_est)
            secs = [p for p in secs if seglen(p) >= a.min_pass * per]
        return secs, delta

    ai, aj = raster_px(Rs, axis)                   # the main pass is pushed towards the side whose edge lies nearer the axis
    L = 1 if Dside[1][ai, aj].mean() <= Dside[-1][ai, aj].mean() else -1
    mains = {L: main_pass(L)}
    if mains[L] is None:
        mains = {-L: main_pass(-L)}
    best = None
    for L, main in mains.items():
        if main is None:
            continue
        for d in (1, -1):                          # main from A to B or back, then the secondary passes, order and ways chosen
            m = main if d > 0 else main[::-1]      # so that the links between them and the leg back to the BS are shortest
            secs, delta = secondaries(main, L, 1 - S if d > 0 else S)
            Lk, seq = order_passes(m[-1], secs, c.bs)
            pieces = [m] + seq
            L_ = sum(seglen(p) for p in pieces) + Lk + float(np.linalg.norm(m[0] - c.bs))
            if best is None or L_ < best[0] - 1e-6:
                best = (L_, L, d, pieces, delta)
    _, L, d, pieces, delta = best
    pieces, bends, (route_cells, off) = bend_to_cover(c, [resample(p, g) for p in pieces], om, Rs, dmin)
    near = []                                      # how far the passes of the way back keep from the smoothed edge, against their wish
    for p in pieces[1:]:
        i, j = raster_px(Rs, resample(p, g))
        near += list(Rs["D"][i, j] - delta[i, j])
    c.raster = dict(Rs, sk=sk, Dside=Dside, edge_left=(bp, left), S=S, delta=delta)
    c.axis, c.pieces, c.side, c.full, c.off = axis, pieces, L, route_cells, off
    i, j = raster_px(Rs, resample(pieces[0], g))
    c.steps[4] = dict(route="parallel", offmax=om, reach_m=round(reach), edge_max_m=round(dmax), edge_min_m=round(dmin),
                      grid_m=round(g, 1), smooth_m=round(a.smooth * c.spacing), axis_km=round(seglen(axis) / 1000, 2),
                      main_km=round(seglen(pieces[0]) / 1000, 2), main_edge_m=[round(float(np.percentile(Rs["D"][i, j], 5))),
                                                                               round(float(np.median(Rs["D"][i, j])))],
                      secondary=len(pieces) - 1, secondary_km=round(sum(seglen(p) for p in pieces[1:]) / 1000, 2),
                      secondary_under_m=round(float(-min(near)), 1) if near and min(near) < 0 else 0.0, side=L, direction=d, bends=bends,
                      beyond=sum(off.get(h, math.inf) > om for h in net), beyond_cells=sorted(h for h in net if off.get(h, math.inf) > om)[:20],
                      max_offset=max(off.get(h, -1) for h in net))


def step5a(c):
    """Flight of step 4a: BS, main pass, secondary passes in order, BS; smoothed; productive order of the cells."""
    a, g = c.a, c.raster["g"]
    parts = []                                     # (polyline, productive)
    for k, p in enumerate(c.pieces):
        if k:
            parts.append((np.array([c.pieces[k - 1][-1], p[0]]), False))
        parts.append((p, True))
    pts, cls = [], []
    for p, prod in parts:
        q = resample(p, g)
        if len(q) < 2:
            q = np.asarray(p, float)
        pts.append(q if not pts else q[1:])
        cls += [prod] * (len(q) if len(cls) == 0 else len(q) - 1)
    pts = np.vstack(pts)
    cls = np.array(cls)
    s_along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    bs_in, bs_out = float(np.linalg.norm(pts[0] - c.bs)), float(np.linalg.norm(pts[-1] - c.bs))
    seen, order, at = set(), [], []
    for (h, prod, s) in zip(point_cells(c, pts), cls, s_along):
        if prod and h in c.area and h not in seen:
            seen.add(h)
            order.append(h)
            at.append(bs_in + s)
    w = max(1, int(round(a.turn / g)))
    kern = np.ones(2 * w + 1) / (2 * w + 1)
    pad = np.vstack([np.repeat(pts[:1], w, 0), pts, np.repeat(pts[-1:], w, 0)])
    sm = np.column_stack([np.convolve(pad[:, 0], kern, "valid"), np.convolve(pad[:, 1], kern, "valid")])
    curves, k = [], 0
    while k < len(sm):
        e = k
        while e + 1 < len(sm) and cls[e + 1] == cls[k]:
            e += 1
        curves.append((sm[k:min(e + 2, len(sm))], not cls[k]))
        k = e + 1
    kk = kinks(sm, a.turn)
    length = float(np.linalg.norm(np.diff(sm, axis=0), axis=1).sum())
    L = length + kk["reversals"] * math.pi * a.turn
    prod_km = sum(float(np.linalg.norm(np.diff(cu, axis=0), axis=1).sum()) for cu, tr in curves if not tr) / 1000
    c.order, c.pos, c.at_m, c.curves, c.legs, c.bs_legs, c.route_xy = order, {x: i for i, x in enumerate(order)}, at, curves, [], \
        (bs_in, bs_out), sm
    c.steps[5] = dict(productive=len(order), flight_km=round(L / 1000, 2), productive_km=round(prod_km, 2),
                      transit_km=round(length / 1000 - prod_km, 2), turnarounds=kk["reversals"], sharp=kk["sharp"],
                      turn_deg_per_km=kk["turn_deg_per_km"], bs_in_km=round(bs_in / 1000, 2), bs_out_km=round(bs_out / 1000, 2))
