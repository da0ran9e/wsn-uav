"""Phase-0 energy model of the forest network (chatlog 451): yearly energy of every device and battery life by role, for the
organisation of p0_deploy.py and the AI cells of p0_ai.py (type (b) AI nodes, whole-area assignment).

    python3 p0_energy.py WORK P0DEP P0AI OUT_DIR [--H 5,6] [--rho 0.2,1,5] [--battery 30000]

WORK a phase-0 folder (map.json, clusters.csv, c<k>-nodesin.csv); P0DEP the output folder of p0_deploy.py (CL, CH, gateway
pairs); P0AI the output folder of p0_ai.py (ai-<map>-global-H<H>.csv). Nothing of the flight or of River is read.

Background flow at the device level. Every device makes fcam rho / 3600 records/s of 528 B (expected; a share fcam of the
devices are cameras), i.e. 528 / 99 packets per record. A record goes from its device to the AI node of its cell's AI cell
(the AI node is the CL of the AI cell): inside a cell along the least-ETX path, from cell to cell over the gateway pair of the
two cells, along the straightest shortest cell path (the routes of p0_ai.py). Links are planned and costed on the mean path
loss of the map's channel: delivery p under Rayleigh fading, +10 dBm, -100 dBm; a hop of p costs 1/p attempts.

Radio: CC2652P at 3 V, TX 22 mA (+10 dBm), RX and listening 6.9 mA, sleep 1 uA (paper/j1/SIM-G2G-RADIO-vi.md section 4,
P0-INSIGHTS M2). Three MACs for the background flow and for staying reachable (the wake-up message of a mission):
  tsch    scheduled slots as IEEE 802.15.4 TSCH (default timeslot template, 10 ms slots): a data attempt costs the sender a
          TX slot (frame 4.256 ms, ACK wait and ACK), the receiver an RX slot (half the 2.2 ms guard, frame, ACK); the BS gives
          every link `--alloc` times the cells its attempts need, at least one every `--tmin` s, and the receiver listens
          (guard only) in the cells left empty; time sync and the wake-up flag ride on enhanced beacons: every device listens
          to one beacon of its parent every `--tsync` s, and every device that is a parent (CL, gateway, in-cell relay) sends one;
  window  GreenOrbs-like synchronous duty cycle: every `--period` s all devices are on for a window long enough for the
          busiest medium's traffic of the period, `--alloc` times over, at least `--wmin` s; frames sent with CSMA;
  lpl     asynchronous low-power listening as ContikiMAC: every device checks the channel `--ccr` times per second (0.6 ms
          at RX current each), a sender repeats the frame for half a check interval on average (80 % of it at TX current).
Also per device and year: a phase-0 setup `--setups` times (`--probe` s awake for link probing), `--missions` missions of
phase 1 (energy per role from M2 policy C of P0-INSIGHTS, k8, urban), the CH's LoRa listening (a channel-activity check of
10 ms at 4.6 mA every `--lora` s). The AI node's matching and storage are left out (energy small; storage is the memory
constraint B_a of STATEMENT V.2).
Writes OUT_DIR/energy-<map>.csv (per H, rho, MAC and role: median, p90, max yearly energy and life on --battery J) and
devices-<map>-H<H>-rho<rho>.csv (every device's yearly energy by component, TSCH).
"""
import argparse, collections, csv, glob, json, math, os, sys

import numpy as np
from scipy.sparse.csgraph import shortest_path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, f"{HERE}/../../../uav-l2/tools"]
import g2g_forest as G  # noqa: E402
import p0_ai  # noqa: E402

V, I_TX, I_RX, I_SLEEP = 3.0, 22e-3, 6.9e-3, 1e-6
YEAR = 365 * 86400.0
PKT, SIZE = 99, 528
T_FRAME, T_ACK, T_GUARD, T_ACKWAIT, T_OVH, T_EB = 4.256e-3, 1.2e-3, 2.2e-3, 0.4e-3, 0.2e-3, 1.8e-3
E_TX = V * (I_TX * T_FRAME + I_RX * (T_ACKWAIT + T_ACK + T_OVH))            # TSCH TxDataRxAck slot
E_RX = V * (I_RX * (T_GUARD / 2 + T_FRAME + T_OVH) + I_TX * T_ACK)         # RxDataTxAck slot
E_RX_FAIL = V * I_RX * (T_GUARD / 2 + T_FRAME + T_OVH)                     # frame lost: listened, no ACK
E_IDLE = V * I_RX * (T_GUARD + T_OVH)                                      # allocated cell left empty
E_EB_TX, E_EB_RX = V * (I_TX * T_EB + I_RX * T_OVH), V * I_RX * (T_GUARD / 2 + T_EB + T_OVH)
MISSION = {"CL": 2.97, "gateway": 3.76, "other": 1.64}                     # J per mission per device, M2 policy C
TAU = 6.5e-3                                                               # medium busy per frame (bg_load.py)


def load(W, P0DEP, P0AI, H):
    name = os.path.basename(W.rstrip("/"))
    ch = json.load(open(f"{W}/map.json"))["channel"]
    prr = lambda d: np.exp(-10 ** ((G.SENS - G.P_TX + ch["pl0"] + 10 * ch["n"] * np.log10(np.maximum(d, 1.0))) / 10))
    cl = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
    xy, cell = [], []
    for k in sorted({*cl.values()}):   # the enumeration of p0_deploy.py
        for r in csv.DictReader(open(f"{W}/c{k}-nodesin.csv")):
            xy.append((float(r["x"]), float(r["y"]))); cell.append((int(r["q"]), int(r["r"])))
    xy = np.array(xy)
    by = collections.defaultdict(list)
    for j, h in enumerate(cell):
        by[h].append(j)
    CL = {(int(r["q"]), int(r["r"])): int(r["cl_new"]) for r in csv.DictReader(open(f"{P0DEP}/{name}-cells.csv"))}
    CH = [int(r["ch_new"]) for r in csv.DictReader(open(f"{P0DEP}/{name}-clusters.csv"))]
    gw = {}
    for r in csv.DictReader(open(f"{P0DEP}/{name}-pairs.csv")):
        a, b = (int(r["qA"]), int(r["rA"])), (int(r["qB"]), int(r["rB"]))
        gw[(a, b)] = (int(r["gwA"]), int(r["gwB"])); gw[(b, a)] = (int(r["gwB"]), int(r["gwA"]))
    ai = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{P0AI}/ai-{name}-global-H{H}.csv"))]
    return name, prr, cl, xy, cell, by, CL, CH, gw, ai


def routes(dom, D, nxt, by, xy, prr, CL, gw, ai, lam):
    """Per device: TX attempts, receptions, lost receptions (per s); per directed link: attempts (per s); every device's
    in-cell parent toward its CL; the cells' busiest-medium frames per s (as bg_load.py, for the window MAC)."""
    N = len(xy)
    tx, rx, rxf = np.zeros(N), np.zeros(N), np.zeros(N)
    link = collections.Counter()
    pred, P = {}, {}
    for h, J in by.items():   # least-ETX paths inside every cell
        Q = xy[J]
        p = prr(np.linalg.norm(Q[:, None] - Q[None], axis=2))
        C = np.where(p >= 0.1, 1 / p, 0.0)
        np.fill_diagonal(C, 0.0)
        _, pr = shortest_path(C, directed=False, return_predecessors=True)
        pred[h], P[h] = pr, p
    loc = {j: i for J in by.values() for i, j in enumerate(J)}

    def hop(u, v, f, p):
        tx[u] += f / p; rx[v] += f; rxf[v] += f * (1 / p - 1); link[(u, v)] += f / p

    def walk(h, s, x, f):   # in-cell least-ETX path s -> x carrying f packets/s
        J, pr, p = by[h], pred[h], P[h]
        i, si, path = loc[x], loc[s], []
        while i != si:
            k = pr[si, i]
            if k < 0:   # no usable path: one direct attempt chain
                path = [(si, loc[x])]
                break
            path.append((k, i)); i = k
        for k, i in reversed(path):
            hop(J[k], J[i], f, max(p[k, i], 1e-3))

    cells = np.arange(len(dom.cells))
    S = np.array(sorted(dom.idx[h] for h in ai))
    key = D[S][:, cells] + np.linalg.norm(dom.xy[S][:, None] - dom.xy[cells][None], axis=2) * 1e-6
    a = S[np.argmin(key, axis=0)]
    framecell = collections.Counter()
    for t in S:
        th = dom.cells[t]
        mem = cells[a == t]
        inflow = collections.defaultdict(list)   # cell index -> [(entry device, packets/s)]
        local = {}
        for c in mem:
            local[c] = lam * len(by[dom.cells[c]])
            for s in by[dom.cells[c]]:
                inflow[c].append((s, lam))
        for L in range(int(D[t, mem].max()), -1, -1):
            for c in [c for c in inflow if D[t, c] == L]:
                h = dom.cells[c]
                if c == t:
                    x, nh = CL[h], None
                else:
                    nh = dom.cells[nxt[t, c]]
                    x = gw[(h, nh)][0]
                tot = 0.0
                for e, f in inflow[c]:
                    if e != x:
                        walk(h, e, x, f)
                    tot += f
                own = local.get(c, 0.0)   # bg_load.py: HE frames per packet in end cells, HT in the cells between
                framecell[c] += 1.5 * tot if c == t else 1.5 * own + 1.7 * (tot - own)
                if nh is not None:
                    u, v = gw[(h, nh)]
                    d = np.linalg.norm(xy[u] - xy[v])
                    hop(u, v, tot, float(prr(d)))
                    inflow[nxt[t, c]].append((v, tot))
                    framecell[(min(c, nxt[t, c]), max(c, nxt[t, c]))] += tot
    parent = {}
    for h, J in by.items():
        r = loc[CL[h]]
        for i, j in enumerate(J):
            if j != CL[h]:
                k = pred[h][r, i]   # next hop from j toward the CL
                parent[j] = J[k] if k >= 0 else CL[h]
    return tx, rx, rxf, link, parent, max(framecell.values())


def energy(A, name, prr, cl, xy, cell, by, CL, CH, gw, ai, dom, D, nxt, rho, H):
    lam = A.fcam * rho / 3600 * SIZE / PKT
    tx, rx, rxf, link, parent, peak = routes(dom, D, nxt, by, xy, prr, CL, gw, ai, lam)
    N = len(xy)
    role = np.array(["other"] * N, dtype=object)
    gwdev = {d for v in gw.values() for d in v}
    for j in gwdev: role[j] = "gateway"
    for j in CL.values(): role[j] = "CL"
    for h in ai: role[CL[h]] = "AI node"
    for j in CH: role[j] = "CH"
    base = np.full(N, V * I_SLEEP * YEAR)
    setup = np.full(N, A.setups * V * I_RX * A.probe)
    miss = np.array([A.missions * MISSION["CL" if r in ("CL", "AI node", "CH") else "gateway" if r == "gateway" else "other"]
                     for r in role])
    lora = np.array([V * 4.6e-3 * 0.010 / A.lora * YEAR if r == "CH" else 0.0 for r in role])
    out = {}
    # TSCH
    idle = np.zeros(N)
    for (u, v), att in link.items():
        idle[v] += max(A.alloc * att, 1 / A.tmin) - att
    par = np.zeros(N, bool)
    for j, p in parent.items(): par[p] = True
    for j in gwdev: par[j] = True
    sync = np.full(N, E_EB_RX / A.tsync * YEAR) + par * (E_EB_TX / A.tsync * YEAR)
    bg = (tx * E_TX + rx * E_RX + rxf * E_RX_FAIL + idle * E_IDLE) * YEAR
    out["tsch"] = dict(sleep=base, sync=sync, bg=bg, setup=setup, missions=miss, lora=lora)
    # synchronous window
    w = max(A.wmin, A.alloc * peak * TAU * A.period)
    win = np.full(N, V * I_RX * w / A.period * YEAR)
    out["window"] = dict(sleep=base, sync=win, bg=tx * V * I_TX * T_FRAME * YEAR, setup=setup, missions=miss, lora=lora)
    # asynchronous LPL
    chk = np.full(N, V * I_RX * 0.6e-3 * A.ccr * YEAR)
    strobe = V * (0.8 * I_TX + 0.2 * I_RX) / (2 * A.ccr)
    out["lpl"] = dict(sleep=base, sync=chk, bg=(tx * strobe + rx * E_RX) * YEAR, setup=setup, missions=miss, lora=lora)
    return role, out, peak * TAU, w


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work"); ap.add_argument("p0dep"); ap.add_argument("p0ai"); ap.add_argument("out")
    ap.add_argument("--H", default="5,6")
    ap.add_argument("--rho", default="0.2,1,5")
    ap.add_argument("--fcam", type=float, default=0.3)
    ap.add_argument("--battery", type=float, default=30000.0, help="J, 2 AA lithium (P0-MODEL section 3)")
    ap.add_argument("--alloc", type=float, default=2.0)
    ap.add_argument("--tmin", type=float, default=60.0)
    ap.add_argument("--tsync", type=float, default=30.0)
    ap.add_argument("--period", type=float, default=3600.0)
    ap.add_argument("--wmin", type=float, default=2.0)
    ap.add_argument("--ccr", type=float, default=8.0)
    ap.add_argument("--setups", type=float, default=12.0)
    ap.add_argument("--probe", type=float, default=60.0)
    ap.add_argument("--missions", type=float, default=12.0)
    ap.add_argument("--lora", type=float, default=10.0)
    A = ap.parse_args()
    os.makedirs(A.out, exist_ok=True)
    dom = p0_ai.Domain(A.work)
    D, nxt = dom.graph()
    rows = []
    for H in map(int, A.H.split(",")):
        name, prr, cl, xy, cell, by, CL, CH, gw, ai = load(A.work, A.p0dep, A.p0ai, H)
        for rho in map(float, A.rho.split(",")):
            role, out, u, w = energy(A, name, prr, cl, xy, cell, by, CL, CH, gw, ai, dom, D, nxt, rho, H)
            for mac, comp in out.items():
                tot = sum(comp.values())
                for r in ("other", "gateway", "CL", "AI node", "CH", "all"):
                    m = np.ones(len(tot), bool) if r == "all" else role == r
                    v = tot[m]
                    j = np.flatnonzero(m)[np.argmax(v)]
                    rows.append(dict(map=name, H=H, rho=rho, mac=mac, role=r, devices=int(m.sum()),
                                     median=float(np.median(v)), p90=float(np.percentile(v, 90)), max=float(v.max()),
                                     life_min_years=A.battery / float(v.max()), life_median_years=A.battery / float(np.median(v)),
                                     **{f"max_{c}": float(comp[c][j]) for c in comp}, busiest_share=u, window_s=w))
            T = out["tsch"]
            with open(f"{A.out}/devices-{name}-H{H}-rho{rho:g}.csv", "w") as f:
                f.write("device,role," + ",".join(T) + ",total\n")
                for j in range(len(role)):
                    f.write(f"{j},{role[j]}," + ",".join(f"{T[c][j]:.2f}" for c in T) + f",{sum(T[c][j] for c in T):.2f}\n")
            print(f"{name} H {H} rho {rho:g}: busiest medium {100 * u:.2f} %, " + ", ".join(
                f"{mac} max {max(sum(c.values())):.0f} J/yr" for mac, c in out.items()))
    with open(f"{A.out}/energy-{name}.csv", "w") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)


if __name__ == "__main__":
    main()
