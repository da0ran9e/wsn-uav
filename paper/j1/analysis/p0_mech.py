"""Phase-0 mechanisms of J1 (chatlog item 445): cheap tests on existing data, without ns-3.

    python3 paper/j1/analysis/p0_mech.py reuse
    python3 paper/j1/analysis/p0_mech.py probe DEPLOY_DIR [--reps 3] [--ks 0,1,3,10,30] [--seed 1]
    python3 paper/j1/analysis/p0_mech.py wake DEPLOY_DIR [--guard 10]
    python3 paper/j1/analysis/p0_mech.py aisites SITE [SITE ...] [--sun 0.25] [--hmax 5]
    python3 paper/j1/analysis/p0_mech.py aiwork WORK [WORK ...] [--sun 0.25] [--hmax 5]

DEPLOY_DIR holds one mission of uav-l2/tools/mission.py (cK-nodes-s35.csv, tour.json, rK-rf-runs.csv, rK-rf-energy.csv).

reuse  cell radius R and the number N of channel colours from the G2G model (M3). With N colours the co-channel cells are
       D = R sqrt(3N) apart, and the PECEE schedule lets each send one frame at a time. For a node R from its receiver (the
       longest one-hop link in a cell) and the 6 co-channel cells of the first tier at D - R, the mean signal-to-interference
       ratio does not depend on R in a log-distance model; the interference does vanish below the noise floor once
       D - R exceeds the distance d_floor where a +10 dBm frame falls to the floor, i.e. for R >= d_floor / (sqrt(3N) - 1).
probe  a link map measured in phase 0 instead of known (M1). river-bin plans with the true mean link quality (path loss and
       the pair's static shadowing): --gwSelect=quality and least-ETX routes inside each cell. Here every node sends k
       beacons, each in its own fading block; the BS estimates each link from both directions (2k beacons), then plans the
       gateway pair of every adjacent cell pair (the best estimated cross link) and every node's least-ETX route to its CL,
       and the plan is scored on the true links. Estimators: distance only (k = 0, the geometry uav-coop-deploy uses),
       beacon count, and RSSI (under Rayleigh fading a power received above the sensitivity S is S plus an exponential
       excess with the link's mean power as mean, so the mean excess of the received beacons estimates the mean power).
wake   wake windows taken from the plan (M2): energy of each node over one mission, three policies. (A) awake from the LoRa
       wake-up at take-off to the end of the last River; (B) awake only from 'guard' s before the UAV enters the node's
       cluster to 'guard' s after that cluster's River ends; (C) the cell radio awake during the pass of its cluster, then
       every radio only until the node's last transmission plus 'guard' (a node that never transmits sleeps after the pass).
       Currents of the TI CC2652P at 3.0 V (paper/j1/SIM-G2G-RADIO-vi.md section 4): TX 22 mA at +10 dBm, RX and listening
       6.9 mA, standby 1 uA.
aisites AI-node candidates from land cover (M5) on the forest windows of paper/j1/analysis/osm_park.py (maps-forest/SITE/cells.csv).
       An AI node needs a solar panel, so it stands only in a land cell with at least 'sun' of its area open to the sky: open land
       (a clearing) or water and wetland (a shore). Per site: the candidates, the share of land cells within hmax hops (over land
       cells) of one, and the AI cells a greedy cover needs to put every coverable land cell within hmax hops, with candidates
       only and with any land cell allowed (the hop limit H of (P0), cc_select.py --hmax).
aiwork the same on a mission map of uav-l2/tools/forest_map.py (WORK with clusters.csv and sky.csv, chatlog 448), two ways: every
       cell assigned to an AI cell of its own cluster over that cluster's cells (as cc_select.py), or to any AI cell over all land
       cells (the global assignment of (P0) in STATEMENT V.2). Per way: clusters without a candidate, share of land cells within
       hmax hops of a candidate, and the AI cells a greedy cover needs.
"""
import argparse, csv, glob, json, math
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

P_TX, SENS, NOISE = 10.0, -100.0, -106.0     # dBm; noise floor: -111 dBm thermal in 2 MHz + 5 dB noise figure


def azevedo(vd, dm=100.0):
    """Azevedo and Santos 2011, 2.414 GHz, eqs. (10)-(15): (PL at 1 m dB, exponent, sigma dB)."""
    n = 0.042 * (dm - 40) ** 0.47 * vd + 0.284 * (dm - 40) ** -0.11 + 2
    return (-0.026 * dm + 0.74) * vd + 40.1, n, 4.4


MODELS = {"urban (ICC, river-bin)": (40.05, 3.5, 7.8), "forest VD = 1": azevedo(1), "forest VD = 3": azevedo(3),
          "forest VD = 6": azevedo(6)}
HEX = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1))


def rng_dist(pl0, n, p):
    """Distance at which a Rayleigh-faded link (no shadowing) succeeds with probability p."""
    return 10 ** ((P_TX - (SENS - 10 * math.log10(math.log(1 / p))) - pl0) / (10 * n))


def reuse(_):
    print("| Kênh | n | PL(1 m) dB | σ dB | tầm 90 % | tầm 50 % | d_floor | SIR N = 3 / 4 / 7 (dB) | R tối thiểu N = 3 / 4 / 7 |")
    print("|---|---|---|---|---|---|---|---|---|")
    for name, (pl0, n, sg) in MODELS.items():
        dfl = 10 ** ((P_TX - NOISE - pl0) / (10 * n))
        sir = [10 * n * math.log10(math.sqrt(3 * N) - 1) - 10 * math.log10(6) for N in (3, 4, 7)]
        rmin = [dfl / (math.sqrt(3 * N) - 1) for N in (3, 4, 7)]
        print(f"| {name} | {n:.2f} | {pl0:.1f} | {sg} | {rng_dist(pl0, n, 0.9):.0f} m | {rng_dist(pl0, n, 0.5):.0f} m | {dfl:.0f} m | "
              + " / ".join(f"{s:.1f}" for s in sir) + " | " + " / ".join(f"{r:.0f} m" for r in rmin) + " |")


def q_of(mean_dbm):
    return np.exp(-10 ** ((SENS - mean_dbm) / 10))


def estimate(mean_dbm, k, rng, d, pl0, n):
    """Estimated success probability of links with true mean power mean_dbm from 2k beacons: (count, RSSI); k = 0: distance only."""
    if k == 0:
        qd = q_of(P_TX - pl0 - 10 * n * np.log10(np.maximum(d, 1.0)))
        return qd, qd
    mu, s = 10 ** (mean_dbm / 10), 10 ** (SENS / 10)
    g = rng.exponential(1.0, mean_dbm.shape + (2 * k,)) * mu[..., None]          # received power, mW, per beacon
    got = g >= s
    r = got.sum(-1)
    q_cnt = (r + 0.5) / (2 * k + 1)
    excess = np.where(got, g - s, 0).sum(-1) / np.maximum(r, 1)
    q_rssi = np.where(r > 0, np.exp(-s / np.maximum(excess, 1e-30)), q_cnt)        # nothing heard: the count estimate
    return q_cnt, q_rssi


def probe(a):
    ks = [int(x) for x in a.ks.split(",")]
    rng = np.random.default_rng(a.seed)
    files = sorted(glob.glob(f"{a.dir}/c*-nodes-s35.csv"))
    clusters = [np.genfromtxt(f, delimiter=",", names=True) for f in files]
    nn = sum(len(c) for c in clusters)
    frames = sum(float(np.genfromtxt(f, delimiter=",", names=True)["hops"]) for f in glob.glob(f"{a.dir}/r*-rf-runs.csv"))
    print(f"{len(clusters)} clusters, {nn} nodes; River frames (hops) over the mission: {frames:.0f}\n")
    print("| Kênh | Ước lượng | k | gateway: q thật / q tốt nhất | gateway q < 0,5 | ETX tới CL: trung bình / p90 / max so với tối ưu | node có ETX ≥ 1,5 × tối ưu | beacon / khung River |")
    print("|---|---|---|---|---|---|---|---|")
    for name, (pl0, n, sg) in MODELS.items():
        res = {}
        for rep in range(a.reps):
            for c in clusters:
                cell = {}
                for i, (q, r) in enumerate(zip(c["q"].astype(int), c["r"].astype(int))): cell.setdefault((q, r), []).append(i)
                xy = np.column_stack([c["x"], c["y"]])
                def links(A, B, sym):
                    d = np.linalg.norm(xy[A][:, None] - xy[B][None], axis=2)
                    x = rng.normal(0, sg, d.shape)
                    if sym: x = np.triu(x, 1) + np.triu(x, 1).T
                    return d, P_TX - pl0 - 10 * n * np.log10(np.maximum(d, 1.0)) - x
                for k in ks:
                    for est in (("distance",) if k == 0 else ("count", "RSSI")):
                        res.setdefault((est, k), {"gw": [], "weak": 0, "ngw": 0, "etx": []})
                # gateway pairs
                for (q, r), A in cell.items():
                    for dq, dr in HEX:
                        B = cell.get((q + dq, r + dr))
                        if B is None or (q + dq, r + dr) < (q, r): continue
                        d, m = links(A, B, False)
                        qt = q_of(m)
                        for k in ks:
                            ests = estimate(m, k, rng, d, pl0, n)
                            for est, qh in zip(("distance",) if k == 0 else ("count", "RSSI"), ests if k else ests[:1]):
                                qq = qt.ravel()[np.lexsort((d.ravel(), -qh.ravel()))[0]]
                                R_ = res[(est, k)]; R_["gw"].append(qq / qt.max()); R_["weak"] += qq < 0.5; R_["ngw"] += 1
                # in-cell routes to the CL
                for (q, r), A in cell.items():
                    if len(A) < 2: continue
                    cl = [j for j, i in enumerate(A) if c["isCL"][i] == 1][0]
                    d, m = links(A, A, True)
                    qt = q_of(m); np.fill_diagonal(qt, 0)
                    opt = dijkstra(np.where(qt > 0, 1 / np.maximum(qt, 1e-9), 0), directed=False, indices=cl)
                    for k in ks:
                        ests = estimate(m, k, rng, d, pl0, n)
                        for est, qh in zip(("distance",) if k == 0 else ("count", "RSSI"), ests if k else ests[:1]):
                            qh = np.triu(qh, 1) + np.triu(qh, 1).T if k else qh.copy()   # one estimate per pair
                            np.fill_diagonal(qh, 0)
                            _, pred = dijkstra(np.where(qh > 0, 1 / np.maximum(qh, 1e-9), 0), directed=False, indices=cl,
                                               return_predecessors=True)
                            for v in range(len(A)):
                                if v == cl: continue
                                t, u = 0.0, v
                                while u != cl and pred[u] >= 0:
                                    t += 1 / max(qt[u, pred[u]], 1e-6); u = pred[u]
                                res[(est, k)]["etx"].append((t if u == cl else np.inf) / opt[v])
        for (est, k), R_ in res.items():
            e = np.array(R_["etx"])
            print(f"| {name} | {est} | {k} | {np.mean(R_['gw']):.3f} | {100 * R_['weak'] / R_['ngw']:.1f} % | "
                  f"{np.mean(e):.3f} / {np.percentile(e, 90):.3f} / {e.max():.2f} | {100 * np.mean(e >= 1.5):.2f} % | {nn * k / frames * 100:.1f} % |")


def wake(a):
    I_TX, I_RX, I_SL, V = 22e-3, 6.9e-3, 1e-6, 3.0
    t = json.load(open(f"{a.dir}/tour.json"))
    legs = {L["cluster"]: L for L in t["legs"]}
    sim = {k: float(np.genfromtxt(f"{a.dir}/r{k}-rf-runs.csv", delimiter=",", names=True)["simS"]) for k in legs}
    T_end = max(legs[k]["leave"] + sim[k] for k in legs)
    E = {p: [] for p in "ABC"}
    role = []
    for k, L in legs.items():
        en = np.genfromtxt(f"{a.dir}/r{k}-rf-energy.csv", delimiter=",", names=True)
        nd = np.genfromtxt(f"{a.dir}/c{k}-nodes-s35.csv", delimiter=",", names=True)
        cl = set(nd["id"][nd["isCL"] == 1].astype(int))
        sim_nodes = set(en["node"].astype(int))
        allids = nd["id"].astype(int)
        wpass = L["leave"] - L["enter"] + 2 * a.guard
        for row in en:
            nr, tx = int(row["radios"]), row["txS"]
            awake = {"A": nr * T_end, "B": nr * (wpass + sim[k]),
                     "C": wpass + (nr * min(sim[k], row["lastTxS"] + a.guard) if row["lastTxS"] >= 0 else 0)}
            for p in "ABC":
                E[p].append(V * (tx * I_TX + (awake[p] - tx) * I_RX + (nr * T_end - awake[p]) * I_SL))
            role.append("CL" if int(row["node"]) in cl else "gateway" if nr > 1 else "khác")
        for v in set(allids) - sim_nodes:      # nodes outside River's cells: listen during the pass only (B, C)
            for p, aw in (("A", T_end), ("B", wpass + sim[k]), ("C", wpass)):
                E[p].append(V * (aw * I_RX + (T_end - aw) * I_SL))
            role.append("ngoài River")
    role = np.array(role)
    print(f"mission: {len(legs)} clusters, pass {min(L['enter'] for L in legs.values()):.0f}-{max(L['leave'] for L in legs.values()):.0f} s, "
          f"River {min(sim.values()):.0f}-{max(sim.values()):.0f} s per cluster, end of the last River {T_end:.0f} s; {len(role)} nodes\n")
    print("| Chính sách | trung bình (J) | p90 (J) | max (J) | CL trung bình | gateway trung bình | node khác trung bình | ngoài River |")
    print("|---|---|---|---|---|---|---|---|")
    for p, lab in (("A", "A: thức suốt nhiệm vụ"), ("B", "B: cửa sổ theo cụm"), ("C", "C: cửa sổ theo vai")):
        e = np.array(E[p])
        print(f"| {lab} | {e.mean():.2f} | {np.percentile(e, 90):.2f} | {e.max():.2f} | " +
              " | ".join(f"{e[role == r].mean():.2f}" for r in ("CL", "gateway", "khác", "ngoài River")) + " |")
    print(f"\nroles: {', '.join(f'{r} {int((role == r).sum())}' for r in ('CL', 'gateway', 'khác', 'ngoài River'))}")


def aisites(a):
    print(f"| Khu | Cell đất | Ứng viên (chỗ trống / bờ nước) | Cell đất trong {a.hmax} chặng của ứng viên | AI cell cần (chỉ ứng viên) | AI cell cần (bất kỳ cell đất) |")
    print("|---|---|---|---|---|---|")
    for site in a.sites:
        c = np.genfromtxt(f"paper/j1/maps-forest/{site}/cells.csv", delimiter=",", names=True)
        R = json.load(open(f"paper/j1/maps-forest/{site}/stats.json"))["R_m"]
        c = c[c["hole"] == 0]
        n = len(c)
        sun = c["open"] + c["water"] + c["wet"] >= a.sun
        shore = sun & (c["water"] + c["wet"] >= 0.1)
        ed = cKDTree(np.column_stack([c["x"], c["y"]])).query_pairs(1.8 * R, output_type="ndarray")
        G = coo_matrix((np.ones(len(ed)), (ed[:, 0], ed[:, 1])), shape=(n, n)).tocsr()
        def cover(src):
            cov = np.zeros((len(src), n), bool)
            for i in range(0, len(src), 400):
                cov[i:i + 400] = dijkstra(G, directed=False, unweighted=True, indices=src[i:i + 400], limit=a.hmax + 0.5) <= a.hmax
            todo, k = cov.any(0), 0
            while todo.any():
                j = np.argmax((cov & todo).sum(1)); todo &= ~cov[j]; k += 1
            return k, cov.any(0).mean()
        src = np.flatnonzero(sun)
        k_c, within = cover(src) if len(src) else (0, 0.0)
        k_a, _ = cover(np.arange(n))
        print(f"| {site} | {n} | {len(src)} ({100 * len(src) / n:.1f} %; bờ {shore.sum()}) | {100 * within:.1f} % | {k_c} | {k_a} |")


def aiwork(a):
    from collections import deque
    NB = ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1))
    print(f"| Bản đồ | Cell đất | Ứng viên | Cụm không có ứng viên | Cell trong {a.hmax} chặng: theo cụm / toàn vùng | AI cell cần: theo cụm / toàn vùng |")
    print("|---|---|---|---|---|---|")
    for w in a.works:
        own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{w}/clusters.csv"))}
        sky = {(int(r["q"]), int(r["r"])): float(r["sky"]) for r in csv.DictReader(open(f"{w}/sky.csv"))}
        cand = {h for h in own if sky.get(h, 0) >= a.sun}
        def ball(src, cells):   # cells within hmax hops of src over cells
            d, dq = {src: 0}, deque([src])
            while dq:
                h = dq.popleft()
                if d[h] == a.hmax: continue
                for e in NB:
                    n = (h[0] + e[0], h[1] + e[1])
                    if n in cells and n not in d: d[n] = d[h] + 1; dq.append(n)
            return set(d)
        def cover(cells, cs):
            balls = {c: ball(c, cells) for c in cs}
            reach = set().union(*balls.values()) if balls else set()
            todo, k = set(reach), 0
            while todo:
                c = max(balls, key=lambda c: len(balls[c] & todo)); todo -= balls[c]; k += 1
            return len(reach), k
        per = [cover({h for h in own if own[h] == k}, [c for c in cand if own[c] == k]) for k in sorted(set(own.values()))]
        g = cover(set(own), list(cand))
        empty = sum(1 for k in set(own.values()) if not any(own[c] == k for c in cand))
        n = len(own)
        print(f"| {w.rstrip('/').split('/')[-1]} | {n} | {len(cand)} | {empty} / {len(set(own.values()))} | "
              f"{100 * sum(r for r, _ in per) / n:.1f} % / {100 * g[0] / n:.1f} % | {sum(k for _, k in per)} / {g[1]} |")


ap = argparse.ArgumentParser()
sub = ap.add_subparsers(dest="cmd", required=True)
sub.add_parser("reuse")
p = sub.add_parser("probe"); p.add_argument("dir"); p.add_argument("--reps", type=int, default=3)
p.add_argument("--ks", default="0,1,3,10,30"); p.add_argument("--seed", type=int, default=1)
p = sub.add_parser("wake"); p.add_argument("dir"); p.add_argument("--guard", type=float, default=10.0)
p = sub.add_parser("aisites"); p.add_argument("sites", nargs="+"); p.add_argument("--sun", type=float, default=0.25)
p.add_argument("--hmax", type=int, default=5)
p = sub.add_parser("aiwork"); p.add_argument("works", nargs="+"); p.add_argument("--sun", type=float, default=0.25)
p.add_argument("--hmax", type=int, default=5)
a = ap.parse_args()
{"reuse": reuse, "probe": probe, "wake": wake, "aisites": aisites, "aiwork": aiwork}[a.cmd](a)
