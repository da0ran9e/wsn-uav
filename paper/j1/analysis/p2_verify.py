"""Phase 2 of J1 (chatlog 495, P2-DEV-vi.md): flight control of team 2, the rotary UAV that verifies, toward weighted targets that
come in over time. The controller runs at the BS. A mission generator and a temporary location inference stand in for phase 1
and for the location layer of phase 2 (both still open), so that the controller can be run and compared.

    python3 p2_verify.py CELLS_DIR MAP_DIR OUT_DIR [--map pl-kego-200-disc] [--missions 1000] [--seed 1] [parameters below]

CELLS_DIR holds the phase-0 outputs of the map (p0_cells.py, <map>-aicells.csv, <map>-aiassign.csv); MAP_DIR the map folders.

World: the networked cells and their lattice adjacency (the person walks on them), the AI cells and their regions, the BS, and the
flight of team 1 (fixed wing, 50 m/s): from the BS to the start of the estimated tour of p0_axis.py (steps 1-5), then along it.
Times are seconds after team 1 takes off.

Mission (generator; P2-DEV mục 2):
  - the person gets lost --lost hours before team 1 takes off, at a uniform cell, walks a correlated random walk over the cells
    (one cell spacing per hop at --vstar m/s, keeps the direction with chance --persist, never turns straight back unless it must)
    for U(--walk-lo, --walk-hi) hours, then stops for good; that cell is the target cell;
  - each passage through a cell is recorded with chance --pd, at a time inside the passage (for the last cell, inside the stay);
  - scores are binormal, N(--dprime, 1) for a recorded cell and N(0, 1) for the others; the time of the best match comes with the
    score (uniform over the lost time when the cell holds no record);
  - an AI cell reports the scores of its whole region U(--delay-lo, --delay-hi) minutes after team 1 has passed it (relay, matching,
    LoRa); the BS expects it at the pass plus the mean delay;
  - only missions with at least one record are kept (STATEMENT ý 26).

Location inference (temporary, a forward filter matched to the generator: it knows --pd, the score model, the lost time and the
range of walking time, but not the persistence of the walk):
  - time runs in steps of one hop of walking from the moment the person got lost; the person starts at a uniform cell, at each step
    moves to a uniform neighbour or, after m moves, stays; m follows from the walking time U(--walk-lo, --walk-hi);
  - a step spent in a reported cell c weighs (1 - pd) + pd L_c T / w if the record time of c falls inside the step and 1 - pd
    otherwise, L_c the likelihood ratio of its score, T the lost time and w the length of the step (the whole stay for the last
    cell); a step in a cell not reported yet weighs 1;
  - the weight of a cell is the chance that the person stopped there, summed over m; it is computed once per set of reported
    regions and shared by all policies;
  - verification is always right: a verified cell weighs 0 and the rest is renormalized, so the weight of a cell found empty moves
    to the cells the trail could also end in.

Controller (--policy plan), at every event (a report in, a verification done, the end of a wait, a battery change):
  1 weights of all cells as above;
  2 plan: the order of the --horizon cells of largest weight that minimizes the sum of weight x completion time of the verification,
    from where team 2 is: built by the ratio weight / (flight + verification) and improved by moving one cell to another place
    (Or-opt) while the sum drops;
  3 go or wait: the mass due while team 2 would fly to the first cell and verify it is the weight of the regions not reported yet
    that the BS expects by then (overdue ones included); go when the first cell weighs at least --beta times that mass, otherwise
    wait for the next report, moving toward the weighted centre of the mass due (staging; team 2 takes off for it);
  4 battery: if after the first cell team 2 could not be back at the BS within --endurance minutes of flight, it flies back first and
    changes batteries (--swap minutes); the same check holds while staging;
  5 fly; a report that comes in flight cuts the leg and the controller decides again from there (redirect);
  6 verify (--sigma s); the person found ends the mission, otherwise the cell weighs 0 from then on.
Policies compared, all with the same weights and battery rule, all waiting on the ground until the first report:
  weight            the largest weight next (ties: the nearest), no waiting, no redirect
  greedy            the largest weight / (flight + verification) next, the rule of uav-l2/tools/l1_rank.py, no waiting, no redirect
  plan              steps 1-6
  plan-nowait       steps 1-6 without waiting
  plan-noredirect   steps 1-6 without redirect
  plan-only         steps 1-6 without waiting and without redirect
  plan-ground       steps 1-6, but a wait on the ground stays at the BS (staging only once in the air)
  oracle            reference: team 2 knows the target cell as soon as its region has reported and flies there from the BS
  bound             lower bound of every policy above: team 2 knows the target cell at the first report and flies there from the BS
Writes OUT_DIR/<map>-p2.csv (per mission and policy: T* from team 1's take-off, found, verifications, distance, waits, redirects,
battery changes) and -p2.json (summary per policy).
"""
import argparse, csv, json, math, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
import p0_axis as AX  # noqa: E402
from p0_ch import centre  # noqa: E402

V1 = 50.0   # team 1, fixed wing, m/s
POLICIES = ("bound", "oracle", "weight", "greedy", "plan", "plan-nowait", "plan-noredirect", "plan-only", "plan-ground")


class World:
    """Cells, lattice, regions, BS and team 1's flight of one map."""

    def __init__(self, cells_dir, map_dir, m, a):
        c = AX.run(cells_dir, map_dir, m, AX.args([cells_dir, map_dir, "/dev/null", "--map", m]), upto=5)
        self.m, self.R, self.lakes, self.axis = m, c.R, c.lakes, c
        self.cells = list(c.cells)
        n = len(self.cells)
        self.idx = {h: i for i, h in enumerate(self.cells)}
        self.spacing = math.sqrt(3) * c.R
        self.XY = np.array([centre(h, c.R) for h in self.cells], float)
        self.D = np.linalg.norm(self.XY[:, None] - self.XY[None], axis=2)
        self.nb = [[self.idx[g] for g in AX.nbrs(h) if g in self.idx] for h in self.cells]
        self.H = np.full((n, n), n, int)                     # hops on the lattice of networked cells
        for s in range(n):
            self.H[s, s], front = 0, [s]
            while front:
                nxt = []
                for u in front:
                    for v in self.nb[u]:
                        if self.H[s, v] == n:
                            self.H[s, v] = self.H[s, u] + 1
                            nxt.append(v)
                front = nxt
        self.bs = np.array(c.bs, float)
        self.dbs = np.linalg.norm(self.XY - self.bs, axis=1)
        self.tour = np.array([self.bs] + [q for cu, _ in c.curves for q in cu])
        self.tour_s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(self.tour, axis=0), axis=1))]
        self.ai = sorted((int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{cells_dir}/{m}-aicells.csv")))
        k_ai = {x: k for k, x in enumerate(self.ai)}
        reg = {(int(r["q"]), int(r["r"])): k_ai[(int(r["ai_q"]), int(r["ai_r"]))]
               for r in csv.DictReader(open(f"{cells_dir}/{m}-aiassign.csv"))}
        assert set(reg) == set(self.cells), "every networked cell needs a region"
        self.reg = np.array([reg[h] for h in self.cells])
        self.q = np.array([self.tour_s[int(np.argmin(np.linalg.norm(self.tour - self.XY[self.idx[x]], axis=1)))] / V1
                           for x in self.ai])               # team 1 passes an AI cell when it flies nearest its centre
        self.T = np.zeros((n, n))                            # one step of the walk the inference assumes: a uniform neighbour
        for u in range(n):
            self.T[u, self.nb[u]] = 1.0 / len(self.nb[u]) if self.nb[u] else 0.0
            if not self.nb[u]:
                self.T[u, u] = 1.0


def mission(W, rng, a):
    """The person's walk, the records, the scores and the reports of one mission (None if nothing was recorded)."""
    n = len(W.cells)
    hop = W.spacing / a.vstar
    t0 = -a.lost * 3600
    end = t0 + rng.uniform(a.walk_lo, a.walk_hi) * 3600
    h, prev, t = int(rng.integers(n)), None, t0
    trail = [(h, t)]
    while t + hop <= end and W.nb[h]:
        opts = W.nb[h]
        straight = None
        if prev is not None:
            (q0, r0), (q1, r1) = W.cells[prev], W.cells[h]
            straight = W.idx.get((2 * q1 - q0, 2 * r1 - r0))
        if straight in opts and rng.random() < a.persist:
            g = straight
        else:
            fwd = [x for x in opts if x != prev] or opts
            g = fwd[int(rng.integers(len(fwd)))]
        t += hop
        prev, h = h, g
        trail.append((h, t))
    rec = {}
    for k, (c, te) in enumerate(trail):
        leave = trail[k + 1][1] if k + 1 < len(trail) else 0.0
        if rng.random() < a.pd:
            rec[c] = max(rec.get(c, -math.inf), te + rng.uniform(0.0, leave - te))
    if not rec:
        return None
    gamma = rng.normal(0.0, 1.0, n)
    td = rng.uniform(t0, 0.0, n)
    for c, tr in rec.items():
        gamma[c] += a.dprime
        td[c] = tr
    return dict(trail=trail, star=h, rec=rec, gamma=gamma, lr=np.exp(a.dprime * gamma - a.dprime ** 2 / 2), td=td,
                report=W.q + 60 * rng.uniform(a.delay_lo, a.delay_hi, len(W.ai)),
                expect=W.q + 60 * (a.delay_lo + a.delay_hi) / 2, cache={})


def location(W, M, done, a):
    """Chance that the person stopped in each cell, given the regions reported so far (forward filter, see the top)."""
    key = done.tobytes()
    if key not in M["cache"]:
        hop, t0 = W.spacing / a.vstar, -a.lost * 3600
        rep = done[W.reg]
        lo, hi = a.walk_lo * 3600, a.walk_hi * 3600
        N = int(hi // hop)

        def stay(s0, s1):                                   # weight of being in each cell during [s0, s1)
            inside = (M["td"] >= s0) & (M["td"] < s1)
            return np.where(rep, (1 - a.pd) + a.pd * M["lr"] * (-t0 / (s1 - s0)) * inside, 1.0)
        alpha, post = np.full(len(W.cells), 1.0 / len(W.cells)), np.zeros(len(W.cells))
        for m in range(N + 1):
            s0 = t0 + m * hop
            pm = max(0.0, min((m + 1) * hop, hi) - max(m * hop, lo)) / (hi - lo)   # chance of exactly m moves
            if pm > 0:
                post += pm * alpha * stay(s0, 0.0)
            alpha = (alpha * stay(s0, s0 + hop)) @ W.T
        M["cache"][key] = post / post.sum()
    return M["cache"][key]


def posterior(W, M, t, verified, a):
    """Weight of every cell (sums to 1) at time t, and which regions have reported."""
    done = M["report"] <= t
    pi = location(W, M, done, a).copy()
    pi[verified] = 0.0
    return pi / pi.sum(), done


_MOVES = {}


def moves(n):
    """Every sequence that moves one element of 0..n-1 to another place."""
    if n not in _MOVES:
        base, rows = list(range(n)), []
        for i in range(n):
            rest = base[:i] + base[i + 1:]
            rows += [rest[:j] + [i] + rest[j:] for j in range(n) if j != i]
        _MOVES[n] = np.array(rows, int).reshape(-1, n)
    return _MOVES[n]


def latency(S, dp, W, w, a):
    """Sum of weight x completion time for each row of S (cell orders), starting at distances dp."""
    legs = np.concatenate([dp[S[:, :1]], W.D[S[:, :-1], S[:, 1:]]], axis=1) / a.v2 + a.sigma
    return (np.cumsum(legs, axis=1) * w[S]).sum(axis=1)


def plan(W, p, pi, a, trace=None):
    """Order of the --horizon cells of largest weight that minimizes the sum of weight x completion time, from position p.
    trace, when given, gets ("plan", order after the ratio construction, its sum, order after Or-opt, its sum)."""
    cand = np.argsort(-pi, kind="stable")[:a.horizon]
    left = [int(c) for c in cand if pi[c] > 0]
    dp = np.linalg.norm(W.XY - p, axis=1)
    seq, d = [], dp
    while left:                                             # ratio construction
        k = int(np.argmax([pi[c] / (d[c] / a.v2 + a.sigma) for c in left]))
        seq.append(left.pop(k))
        d = W.D[seq[-1]]
    seq = np.array(seq, int)
    best = latency(seq[None], dp, W, pi, a)[0]
    first = ([int(c) for c in seq], float(best))
    while len(seq) > 1:                                     # Or-opt, best move each round
        S = seq[moves(len(seq))]
        c = latency(S, dp, W, pi, a)
        k = int(np.argmin(c))
        if c[k] >= best - 1e-12:
            break
        seq, best = S[k], c[k]
    if trace is not None:
        trace.append(("plan",) + first + ([int(c) for c in seq], float(best)))
    return [int(c) for c in seq]


def fly(W, M, a, policy, trace=None):
    """One mission for one policy. Returns T* (s after team 1's take-off; None if not found within --cap hours) and counts."""
    log = trace.append if trace is not None else (lambda *_: None)
    if policy in ("oracle", "bound"):
        k = M["star"]
        t = float(M["report"][W.reg[k]] if policy == "oracle" else M["report"].min())
        log(("fly", t, t + W.dbs[k] / a.v2, W.bs.copy(), W.XY[k].copy(), k, False))
        log(("verify", t + W.dbs[k] / a.v2, t + W.dbs[k] / a.v2 + a.sigma, k, True))
        return t + W.dbs[k] / a.v2 + a.sigma, dict(verifications=1, km=W.dbs[k] / 1000, waits=0, redirects=0, swaps=0)
    wait_ok = policy in ("plan", "plan-noredirect", "plan-ground")
    redirect = policy in ("plan", "plan-nowait", "plan-ground")
    reports = np.sort(M["report"])
    t, p, flown, air = float(reports[0]), W.bs.copy(), 0.0, False
    E, cap, v = 60 * a.endurance, 3600 * a.cap, a.v2
    out = dict(verifications=0, km=0.0, waits=0, redirects=0, swaps=0)
    verified = []

    def home(t, p):                                         # back to the BS and change batteries
        tb = float(np.linalg.norm(p - W.bs)) / v
        log(("back", t, t + tb, p.copy(), W.bs.copy()))
        log(("swap", t + tb, t + tb + 60 * a.swap))
        out["km"] += tb * v / 1000
        out["swaps"] += 1
        return t + tb + 60 * a.swap
    while t < cap:
        pi, done = posterior(W, M, t, verified, a)
        later = reports[reports > t]
        nxt = float(later[0]) if len(later) else None
        dp = np.linalg.norm(W.XY - p, axis=1)
        order = None
        if policy == "weight":
            k = int(np.lexsort((dp, -pi))[0])
        elif policy == "greedy":
            k = int(np.argmax(pi / (dp / v + a.sigma)))
        else:
            order = plan(W, p, pi, a, trace)
            k = order[0]
        busy = dp[k] / v + a.sigma
        late = ~done & (M["expect"] <= t + busy)
        due = float(pi[late[W.reg]].sum())
        log(("decide", t, p.copy(), pi, order, k, due))
        if wait_ok and nxt is not None and pi[k] < a.beta * due:
            out["waits"] += 1
            if policy == "plan-ground" and not air:
                log(("wait", t, nxt))
                t = nxt
                continue
            cells = np.flatnonzero(late[W.reg])
            goal = (pi[cells] @ W.XY[cells]) / pi[cells].sum()
            d = float(np.linalg.norm(goal - p))
            f = min(1.0, v * (nxt - t) / d) if d > 0 else 0.0
            q = p + f * (goal - p)
            if flown + (nxt - t) + float(np.linalg.norm(q - W.bs)) / v > E:
                t, p, flown, air = home(t, p), W.bs.copy(), 0.0, False
                continue
            log(("stage", t, nxt, p.copy(), q.copy()))
            out["km"] += f * d / 1000
            p, flown, air, t = q, flown + (nxt - t), True, nxt
            continue
        if flown + busy + W.dbs[k] / v > E:
            t, p, flown, air = home(t, p), W.bs.copy(), 0.0, False
            continue
        air = True
        t1 = t + dp[k] / v
        if redirect and nxt is not None and nxt < t1:       # a report comes in flight: fly until then, decide again
            f = (nxt - t) / (t1 - t)
            q = p + f * (W.XY[k] - p)
            log(("fly", t, nxt, p.copy(), q.copy(), k, True))
            out["km"] += f * dp[k] / 1000
            out["redirects"] += 1
            p, flown, t = q, flown + (nxt - t), nxt
            continue
        log(("fly", t, t1, p.copy(), W.XY[k].copy(), k, False))
        out["km"] += dp[k] / 1000
        p, flown, t = W.XY[k].copy(), flown + busy, t1 + a.sigma
        out["verifications"] += 1
        log(("verify", t1, t, k, k == M["star"]))
        if k == M["star"]:
            return t, out
        verified.append(k)
    return None, out


def args(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cells_dir"); ap.add_argument("map_dir"); ap.add_argument("out")
    ap.add_argument("--map", default="pl-kego-200-disc")
    ap.add_argument("--missions", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--policies", default=",".join(POLICIES))
    ap.add_argument("--v2", type=float, default=15.0, help="team 2 speed, m/s (STATEMENT ý 40)")
    ap.add_argument("--sigma", type=float, default=78.0, help="one verification, s (STATEMENT ý 40)")
    ap.add_argument("--endurance", type=float, default=30.0, help="minutes of flight per battery")
    ap.add_argument("--swap", type=float, default=5.0, help="minutes to change batteries at the BS")
    ap.add_argument("--beta", type=float, default=1.0, help="go when the first cell weighs at least beta x the mass due meanwhile")
    ap.add_argument("--horizon", type=int, default=12, help="cells of largest weight put in the plan")
    ap.add_argument("--lost", type=float, default=3.0, help="hours lost before team 1 takes off")
    ap.add_argument("--walk-lo", type=float, default=0.5)
    ap.add_argument("--walk-hi", type=float, default=2.5)
    ap.add_argument("--vstar", type=float, default=0.4, help="walking speed of the person, m/s")
    ap.add_argument("--persist", type=float, default=0.6, help="chance to keep the direction at each hop")
    ap.add_argument("--pd", type=float, default=0.7, help="chance that a passage through a cell is recorded")
    ap.add_argument("--dprime", type=float, default=2.5, help="binormal separation of the scores")
    ap.add_argument("--delay-lo", type=float, default=4.0, help="minutes from team 1's pass to the report at the BS")
    ap.add_argument("--delay-hi", type=float, default=8.0)
    ap.add_argument("--cap", type=float, default=3.0, help="hours after team 1's take-off before a mission counts as not found")
    return ap.parse_args(argv)


def summary(rows, pol):
    R = [r for r in rows if r["policy"] == pol]
    T = np.array([r["T"] if r["found"] else math.inf for r in R], float) / 60
    pct = lambda q: round(float(np.percentile(T, q)), 2) if np.isfinite(np.percentile(T, q)) else None  # noqa: E731
    return dict(found=round(float(np.isfinite(T).mean()), 4), mean_found_min=round(float(T[np.isfinite(T)].mean()), 2),
                p50_min=pct(50), p90_min=pct(90), p95_min=pct(95),
                **{k: round(float(np.mean([r[k] for r in R])), 3) for k in ("verifications", "km", "waits", "redirects", "swaps")})


def draw(W, a):
    """Missions 0, 1, ... of --seed, skipping the draws with no record; yields (k, mission, draws skipped so far)."""
    k, skipped = 0, 0
    while True:
        M = mission(W, np.random.default_rng([a.seed, k + skipped]), a)
        if M is None:
            skipped += 1
            continue
        yield k, M, skipped
        k += 1


def main():
    a = args()
    os.makedirs(a.out, exist_ok=True)
    W = World(a.cells_dir, a.map_dir, a.map, a)
    pols = a.policies.split(",")
    rows, skipped = [], 0
    for k, M, skipped in draw(W, a):
        if k == a.missions:
            break
        for pol in pols:
            T, o = fly(W, M, a, pol)
            rows.append(dict(mission=k, policy=pol, T=round(T, 1) if T is not None else "", found=int(T is not None),
                             **{x: round(y, 3) for x, y in o.items()}, records=len(M["rec"]),
                             target_recorded=int(M["star"] in M["rec"]), first_report=round(float(M["report"].min()), 1)))
    with open(f"{a.out}/{a.map}-p2.csv", "w") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    summ = dict(map=a.map, missions=a.missions, skipped_no_record=skipped,
                params={x: y for x, y in vars(a).items() if x not in ("cells_dir", "map_dir", "out")},
                **{pol: summary(rows, pol) for pol in pols})
    json.dump(summ, open(f"{a.out}/{a.map}-p2.json", "w"), indent=1)
    print(json.dumps({x: y for x, y in summ.items() if x != "params"}))


if __name__ == "__main__":
    main()
