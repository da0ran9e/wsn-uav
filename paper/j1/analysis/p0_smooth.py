"""Smoothed-boundary route of the axis clustering (chatlog 513, REVIEW mục 4.13), used by p0_axis.py --route smooth in place of steps
4-5. The passes of --route passes (mục 512) follow the jagged edge of the cell lattice, so the assumed flight path had many kinks; here
the land boundary of the networked area is smoothed first, on a fine raster, and the flight path is drawn on the smoothed area.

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


def disc(r):
    k = int(math.ceil(r))
    y, x = np.ogrid[-k:k + 1, -k:k + 1]
    return x * x + y * y <= r * r


def step4s(c):
    """Smoothed area, pass region and closed walk on the pixel grid."""
    import p0_axis as A
    a = c.a
    om = c.offmax = a.relay_hops + int(a.cov // c.spacing)
    g = a.grid * c.spacing
    reach = (om + 0.5) * c.spacing                 # a pass this far from the edge still reaches the cells at the edge
    net = set(c.cells)
    pts = np.array([centre(h, c.R) for h in c.area])
    lo, hi = pts.min(0) - 3 * c.spacing, pts.max(0) + 3 * c.spacing
    X = lo[0] + g * np.arange(int(math.ceil((hi[0] - lo[0]) / g)) + 1)
    Y = lo[1] + g * np.arange(int(math.ceil((hi[1] - lo[1]) / g)) + 1)
    CQ, CR = cells_of(c, X, Y)
    key = lambda q, r: (q + 20000) * 40000 + (r + 20000)  # noqa: E731
    K = key(CQ, CR)
    M = np.isin(K, [key(*h) for h in c.area])
    Ms = ndimage.gaussian_filter(M.astype(float), a.smooth * c.spacing / g) >= 0.5 if a.smooth > 0 else M.copy()
    lab, n = ndimage.label(Ms, structure=np.ones((3, 3)))
    if n > 1:                                      # keep the pieces holding a cell's worth of pixels at least
        size = ndimage.sum(Ms, lab, range(1, n + 1))
        Ms &= np.isin(lab, [k + 1 for k in range(n) if size[k] * g * g >= 1.5 * SQ3 * c.R ** 2])
    D = ndimage.distance_transform_edt(Ms) * g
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
    sk = {tuple(p) for p in np.argwhere(thin(Ms))}
    nb8 = lambda p, P: [(p[0] + d[0], p[1] + d[1]) for d in N8 if (p[0] + d[0], p[1] + d[1]) in P]  # noqa: E731
    while True:                                    # drop staircase pixels whose neighbours touch each other: lines one pixel wide
        drop = []
        for p in sorted(sk):
            nb = nb8(p, sk)
            if len(nb) >= 2 and len(A.groups_on(set(nb), lambda q: [x for x in nb8(q, set(nb))])) == 1:
                drop.append(p)
                sk.discard(p)
        if not drop:
            break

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
