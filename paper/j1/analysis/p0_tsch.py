"""Phase-0 plan of the scheduled (TSCH-like) MAC on a forest map, the inputs of the level-1 energy model, and the level-0
expectation of every device's energy on that same plan (paper/j1/ENERGY-MODEL-vi.md, chatlog 452).

    python3 p0_tsch.py WORK P0DEP P0AI OUT [--H 5] [--rho 1] [--seed 1] [--params energy_params.yaml]

WORK a phase-0 folder (map.json, clusters.csv, c<k>-nodesin.csv), P0DEP the output of p0_deploy.py, P0AI that of p0_ai.py.
What the base station plans in phase 0, without the flight, on the links it measured (--plan-on static, the default: the
map's mean path loss plus the static shadowing of every device pair, the very draws of the ns-3 channel ForestG2gLoss for
the same --seed, as phase-0 link probing would estimate them; fading is averaged as Rayleigh) or on the mean path loss
alone (--plan-on mean, as p0_energy.py):
- one tree toward the AI nodes: every cell sends to the AI node of its AI cell (p0_ai.py, whole-area assignment, H cell
  hops); inside a cell along the least-ETX path to the cell's exit (the gateway of the pair toward the next cell on the
  cell path, or, in the AI cell, the CL, which is the AI node); from cell to cell over the gateway pair (with --plan-on
  static the pair of devices of the two cells with the best measured link replaces that of p0_deploy.py, chosen there on
  the mean path loss). Each device thus has one parent;
- which devices are cameras (a share camera_share, drawn with --seed: the base station knows what it installed);
- the cells of every link: `alloc` times the attempts its planned load needs at --rho (a frame costs 1/PRR attempts), at
  least one per slotframe; `eb_per_frame` beacon cells per parent, heard by all its children;
- slot offsets free at both ends of a cell (at the parent and every child for a beacon), not reused with the same channel
  offset within reuse_m of either end; channel offsets by the 7-colour pattern of the cells for links inside a cell and
  for beacons, one of the 9 other offsets for a gateway pair.
Writes, in OUT:
  <map>-devices.csv  id,x,y,role,camera,parent,lora,sink   (input of wsn-energy-bg)
  <map>-cells.csv    dev,offset,choff,type,peer            (input of wsn-energy-bg; type 0 TX data, 1 RX data, 2 TX EB, 3 RX EB)
  <map>-args.txt     the other flags of wsn-energy-bg, from the parameters and the map's channel
  <map>-plan.csv     per device: role, parent, depth, load, PRR to the parent, cells, and the level-0 expectation of its
                     yearly energy by part in background operation on this plan
  <map>-plan.json    totals of the plan
The slot timing of the parameters is the IEEE 802.15.4 default template, fixed in wsn-energy/model/slot-mac.h.
"""
import argparse, collections, csv, json, math, os, sys

import numpy as np
import yaml
from scipy.sparse.csgraph import shortest_path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, f"{HERE}/../../../uav-l2/tools"]
import p0_ai  # noqa: E402
import p0_energy  # noqa: E402

YEAR = 365 * 86400.0
TYPE_TX, TYPE_RX, TYPE_TXEB, TYPE_RXEB = 0, 1, 2, 3
ROLE = {"other": "other", "gateway": "gateway", "CL": "CL", "AI node": "AI", "CH": "CH"}


U64 = np.uint64


def mix(x):   # splitmix64, as ForestG2gLoss (wsn-energy/model/forest-g2g-loss.cc)
    with np.errstate(over="ignore"):
        x = x + U64(0x9e3779b97f4a7c15)
        x = (x ^ (x >> U64(30))) * U64(0xbf58476d1ce4e5b9)
        x = (x ^ (x >> U64(27))) * U64(0x94d049bb133111eb)
        return x ^ (x >> U64(31))


def shadow_db(seed, a, b, sigma):
    """Static shadowing of device pairs (a, b), dB: the draw of ForestG2gLoss for the same seed."""
    a, b = np.broadcast_arrays(np.asarray(a), np.asarray(b))
    lo, hi = np.minimum(a, b).astype(U64), np.maximum(a, b).astype(U64)
    h = mix(mix(mix(np.array([seed], dtype=U64)) ^ ((lo << U64(32)) | hi)) ^ U64(1))
    unit = lambda x: ((x >> U64(11)).astype(np.float64) + 0.5) * 2.0 ** -53
    return sigma * np.sqrt(-2 * np.log(unit(h))) * np.cos(2 * np.pi * unit(mix(h)))


def link_prr(xy, ch, P, seed, static):
    """Delivery probability of a frame on links (a, b) under Rayleigh fading: P(received power above the sensitivity)."""
    ptx, sens = P["radio"]["tx_power_dBm"], P["radio"]["sens_dBm"]

    def f(a, b):
        d = np.linalg.norm(xy[a] - xy[b], axis=-1)
        prx = ptx - (ch["pl0"] + 10 * ch["n"] * np.log10(np.maximum(d, 1.0)))
        if static:
            prx = prx - shadow_db(seed, a, b, ch["sigma"])
        return np.exp(-10 ** ((sens - prx) / 10))
    return f


def load_params(path):
    raw = yaml.safe_load(open(path))
    return {sec: {k: v["value"] for k, v in d.items()} for sec, d in raw.items()}


def colour(h):
    q, r = h
    return (q + 3 * r) % 7


def pair_choff(h1, h2):
    (a, b), (c, d) = sorted([h1, h2])
    return 7 + ((a * 73856093) ^ (b * 19349663) ^ (c * 83492791) ^ (d * 50331653)) % 9


def tree(A, P):
    """Parent of every device, roles, cameras, positions, the PRR function and the map name."""
    dom = p0_ai.Domain(A.work)
    D, nxt = dom.graph()
    name, _, cl, xy, cell, by, CL, CH, gw, ai = p0_energy.load(A.work, A.p0dep, A.p0ai, A.H)
    N = len(xy)
    ch = json.load(open(f"{A.work}/map.json"))["channel"]
    prr = link_prr(xy, ch, P, A.seed, A.plan_on == "static")
    loc = {j: i for J in by.values() for i, j in enumerate(J)}
    pred = {}
    for h, J in by.items():   # least-ETX paths inside every cell, as p0_energy.py
        J = np.array(J)
        p = prr(J[:, None], J[None, :])
        C = np.where(p >= 0.1, 1 / p, 0.0)
        np.fill_diagonal(C, 0.0)
        _, pred[h] = shortest_path(C, directed=False, return_predecessors=True)
    if A.plan_on == "static":   # the gateway pair of two adjacent cells: their two devices with the best measured link
        for h1, h2 in [k for k in gw if k[0] < k[1]]:
            U, V = np.array(by[h1]), np.array(by[h2])
            pp = prr(U[:, None], V[None, :]) - 1e-9 * np.linalg.norm(xy[U][:, None] - xy[V][None], axis=2)
            i, k = np.unravel_index(np.argmax(pp), pp.shape)
            gw[(h1, h2)], gw[(h2, h1)] = (int(U[i]), int(V[k])), (int(V[k]), int(U[i]))
    cells = np.arange(len(dom.cells))
    S = np.array(sorted(dom.idx[h] for h in ai))
    key = D[S][:, cells] + np.linalg.norm(dom.xy[S][:, None] - dom.xy[cells][None], axis=2) * 1e-6
    a = S[np.argmin(key, axis=0)]
    parent = np.full(N, -2)
    chops = np.zeros(N, int)
    for c in cells:
        h = dom.cells[c]
        if h not in by:
            continue
        t, J = a[c], by[h]
        if c == t:
            x, v = CL[h], -1
        else:
            x, v = gw[(h, dom.cells[nxt[t, c]])]
        parent[x] = v
        for j in J:
            if j != x:
                k = pred[h][loc[x], loc[j]]   # j's neighbour on the least-ETX path from the exit x to j
                parent[j] = J[k] if k >= 0 else x
        chops[J] = int(D[t, c])
    assert (parent >= -1).all(), "a device without a parent"
    role = np.array(["other"] * N, dtype=object)
    for v in gw.values():
        for j in v:
            role[j] = "gateway"
    for j in CL.values():
        role[j] = "CL"
    for h in ai:
        role[CL[h]] = "AI node"
    for j in CH:
        role[j] = "CH"
    cam = np.random.default_rng(A.seed).random(N) < P["vision"]["camera_share"]
    return name, prr, xy, cell, parent, chops, role, cam, set(CH)


def schedule(A, P, xy, cell, parent, load, q):
    """Cells of every link and beacon: (dev, offset, choff, type, peer) rows; cells per link."""
    M = P["mac"]
    L, neb, alloc = int(M["frame_len"]), int(M["eb_per_frame"]), M["alloc"]
    Tf = L * M["slot_us"] * 1e-6
    R2 = M["reuse_m"] ** 2
    N = len(xy)
    rng = np.random.default_rng(A.seed + 1)
    nlink = np.where(parent >= 0, np.maximum(1, np.ceil(alloc * load / np.maximum(q, 1e-9) * Tf - 1e-9)), 0).astype(int)
    children = collections.defaultdict(list)
    for j in range(N):
        if parent[j] >= 0:
            children[int(parent[j])].append(j)
    busy = [set() for _ in range(N)]
    used = collections.defaultdict(list)   # (offset, choff) -> ends (x, y) of the cells there
    rows = []

    def fits(offs, ch, devs, pts):
        for o in offs:
            for d in devs:
                if o in busy[d]:
                    return False
            for e in used[(o, ch)]:
                if np.min(((pts - e) ** 2).sum(axis=1)) < R2:
                    return False
        return True

    def place(span, step, ch, devs, pts):
        def tries():
            yield from rng.integers(0, span, size=400)
            yield from rng.permutation(span)   # only if 400 random draws all failed
        for o in tries():
            offs = [int(o) + k * step for k in range(L // span if step else 1)]
            if fits(offs, ch, devs, pts):
                for o2 in offs:
                    for d in devs:
                        busy[d].add(o2)
                    used[(o2, ch)].extend(pts)
                return offs
        raise RuntimeError(f"no free slot for devices {devs[:5]}")

    half = L // neb
    for p in sorted(children, key=lambda p: -len(children[p])):   # beacons first: they bind a parent and all its children
        devs = [p] + children[p]
        ch = colour(cell[p])
        for o in place(half, half, ch, devs, xy[devs]):
            rows.append((p, o, ch, TYPE_TXEB, -1))
            rows.extend((c, o, ch, TYPE_RXEB, p) for c in children[p])
    for j in np.argsort(-nlink, kind="stable"):
        if parent[j] < 0:
            continue
        p = int(parent[j])
        ch = colour(cell[j]) if cell[j] == cell[p] else pair_choff(cell[j], cell[p])
        for _ in range(nlink[j]):
            (o,) = place(L, 0, ch, [int(j), p], xy[[j, p]])
            rows.append((int(j), o, ch, TYPE_TX, p))
            rows.append((p, o, ch, TYPE_RX, int(j)))
    return rows, nlink, children


def expectation(P, parent, children, load, q, nlink, cam, sink, lora):
    """Level-0 expectation of every device's background energy on the plan, J per year by part."""
    R, S, M, B = P["radio"], P["soc"], P["mac"], P["battery"]
    V, us = B["voltage_V"], 1e-6
    rec, pay, ovh = P["vision"]["record_B"], M["payload_B"], M["mac_overhead_B"]
    nfrag = math.ceil(rec / pay)
    T_full, T_last = (6 + pay + ovh) * 32 * us, (6 + rec - (nfrag - 1) * pay + ovh) * 32 * us
    T_f = ((nfrag - 1) * T_full + T_last) / nfrag
    T_ack, T_eb = (6 + M["ack_B"]) * 32 * us, (6 + M["eb_B"]) * 32 * us
    rxtx, guard = M["rx_tx_us"] * us, M["rx_wait_us"] * us
    early = (M["tx_offset_us"] - M["rx_offset_us"]) * us        # a receiver listens this long before a frame starts
    ackgap = (M["tx_ack_delay_us"] - M["rx_ack_delay_us"]) * us  # the sender listens this long before the ACK starts
    Irx, Itx, Iti, Isu = R["i_rx_A"], R["i_tx_A"], R["i_txidle_A"], R["i_startup_A"]
    r_tx_ok = V * (Iti * rxtx + Itx * T_f + Isu * rxtx + Irx * (ackgap + T_ack))
    r_tx_fail = V * (Iti * rxtx + Itx * T_f + Isu * rxtx + Irx * M["ack_wait_us"] * us)
    r_rx_ok = V * (Isu * rxtx + Irx * (early + T_f) + Iti * rxtx + Itx * T_ack)
    r_rx_idle = V * (Isu * rxtx + Irx * guard)
    r_eb_tx = V * (Iti * rxtx + Itx * T_eb)
    r_eb_rx = V * (Isu * rxtx + Irx * (early + T_eb))
    c_tx, c_rx, c_chk = (S["p_active_W"] * S[k] for k in ("cpu_tx_s", "cpu_rx_s", "cpu_check_s"))
    Tf = M["frame_len"] * M["slot_us"] * us
    eb = M["eb_per_frame"] / Tf
    N = len(parent)
    att = np.where(parent >= 0, load / np.maximum(q, 1e-9), 0.0)
    ncell = nlink / Tf
    radio, cpu = np.zeros(N), np.zeros(N)
    has = parent >= 0
    radio += has * (load * r_tx_ok + (att - load) * r_tx_fail)
    cpu += has * (att * c_tx + np.maximum(ncell - att, 0) * c_chk)
    radio += has * eb * (q * r_eb_rx + (1 - q) * r_rx_idle)
    cpu += has * eb * c_rx
    for p, ch in children.items():
        cs = np.array(ch)
        radio[p] += (load[cs] * r_rx_ok + (ncell[cs] - load[cs]) * r_rx_idle).sum() + eb * r_eb_tx
        cpu[p] += ncell[cs].sum() * c_rx + eb * c_tx
    Vi, Lo, St, Bo = P["vision"], P["lora"], P["store"], P["board"]
    rho = P["traffic"]["rho_per_h"]
    vision = cam * Vi["p_on_W"] * (rho * Vi["t_person_s"] + Vi["false_per_h"] * Vi["t_false_s"]) / 3600
    board = np.where(cam, Bo["p_floor_camera_W"], Bo["p_floor_sensor_W"])
    lor = lora * (Lo["p_sleep_W"] + Lo["t_cad_s"] / Lo["cad_period_s"] * (Lo["p_cad_W"] - Lo["p_sleep_W"]))
    rec_ps = load / nfrag                                          # records per second through each device
    sink_rec = np.where(sink, rec_ps + cam * rho / 3600, 0.0)      # what an AI node stores: its tree and its own camera
    store = sink * St["p_write_W"] * (St["init_s"] / St["flush_period_s"] + sink_rec * rec / St["rate_Bps"])
    parts = dict(radio=radio, soc=cpu + S["p_standby_W"], board=board, vision=vision, lora=lor, store=store)
    return {k: v * YEAR for k, v in parts.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work"); ap.add_argument("p0dep"); ap.add_argument("p0ai"); ap.add_argument("out")
    ap.add_argument("--H", type=int, default=5)
    ap.add_argument("--rho", type=float, default=None, help="people per hour per camera (default: the parameters')")
    ap.add_argument("--seed", type=int, default=1, help="cameras, slot offsets, and the channel's shadowing (ns-3 --chanSeed)")
    ap.add_argument("--plan-on", choices=["static", "mean"], default="static")
    ap.add_argument("--params", default=f"{HERE}/energy_params.yaml")
    A = ap.parse_args()
    P = load_params(A.params)
    if A.rho is not None:
        P["traffic"]["rho_per_h"] = A.rho
    os.makedirs(A.out, exist_ok=True)
    name, prr, xy, cell, parent, chops, role, cam, CH = tree(A, P)
    N = len(xy)
    nfrag = math.ceil(P["vision"]["record_B"] / P["mac"]["payload_B"])
    rho = P["traffic"]["rho_per_h"]
    load = cam * rho / 3600 * nfrag   # frames per second each device makes
    children0 = collections.defaultdict(list)
    for j in range(N):
        if parent[j] >= 0:
            children0[int(parent[j])].append(j)
    order, depth = [], np.zeros(N, int)
    stack = [int(j) for j in np.flatnonzero(parent == -1)]
    while stack:
        j = stack.pop()
        order.append(j)
        for c in children0[j]:
            depth[c] = depth[j] + 1
            stack.append(c)
    assert len(order) == N, "the parents do not form a forest rooted at the AI nodes"
    for j in reversed(order):
        if parent[j] >= 0:
            load[parent[j]] += load[j]
    q = np.where(parent >= 0, np.clip(prr(np.arange(N), np.maximum(parent, 0)), 0.05, 1.0), 1.0)
    rows, nlink, children = schedule(A, P, xy, cell, parent, load, q)
    sink = parent == -1
    lora = np.array([j in CH for j in range(N)])
    E = expectation(P, parent, children, load, q, nlink, cam, sink, lora)
    tot = sum(E.values())
    with open(f"{A.out}/{name}-devices.csv", "w") as f:
        f.write("id,x,y,role,camera,parent,lora,sink\n")
        for j in range(N):
            f.write(f"{j},{xy[j,0]:.2f},{xy[j,1]:.2f},{ROLE[role[j]]},{int(cam[j])},{int(parent[j])},{int(lora[j])},{int(sink[j])}\n")
    with open(f"{A.out}/{name}-cells.csv", "w") as f:
        f.write("dev,offset,choff,type,peer\n")
        f.writelines(f"{a},{b},{c},{t},{p}\n" for a, b, c, t, p in rows)
    rxc = np.zeros(N, int)
    for p, ch in children.items():
        rxc[p] = nlink[ch].sum()
    with open(f"{A.out}/{name}-plan.csv", "w") as f:
        f.write("id,role,camera,sink,parent,depth,cell_hops,prr,load_fps,cells_tx,cells_rx,children," +
                ",".join(f"{k}_J" for k in E) + ",total_J\n")
        for j in range(N):
            f.write(f"{j},{ROLE[role[j]]},{int(cam[j])},{int(sink[j])},{int(parent[j])},{depth[j]},{chops[j]},{q[j]:.4f},"
                    f"{load[j]:.6g},{nlink[j]},{rxc[j]},{len(children.get(j, []))}," +
                    ",".join(f"{E[k][j]:.3f}" for k in E) + f",{tot[j]:.3f}\n")
    ch = json.load(open(f"{A.work}/map.json"))["channel"]
    Pr, S, M, Vi, Lo, St, Bo, C, Bt = (P[k] for k in ("radio", "soc", "mac", "vision", "lora", "store", "board", "channel",
                                                       "battery"))
    args = dict(chanSeed=A.seed, pl0=ch["pl0"], exp=ch["n"], sigma=ch["sigma"], coherence=C["coherence_s"], ricianK=C["rician_K"],
                maxLoss=C["max_loss_dB"], txPower=Pr["tx_power_dBm"], sens=Pr["sens_dBm"], iRx=Pr["i_rx_A"],
                iTx=Pr["i_tx_A"], iTxIdle=Pr["i_txidle_A"], iStartup=Pr["i_startup_A"], batteryJ=Bt["usable_J"],
                voltage=Bt["voltage_V"], pStandby=S["p_standby_W"], pActive=S["p_active_W"], cpuTx=S["cpu_tx_s"],
                cpuRx=S["cpu_rx_s"], cpuCheck=S["cpu_check_s"], pFloorCamera=Bo["p_floor_camera_W"],
                pFloorSensor=Bo["p_floor_sensor_W"], pVision=Vi["p_on_W"], tPerson=Vi["t_person_s"],
                tFalse=Vi["t_false_s"], falseRate=Vi["false_per_h"], recordBytes=Vi["record_B"], rho=rho,
                payload=M["payload_B"], frameLen=M["frame_len"], maxRetries=M["max_retries"], queueCap=M["queue_cap"],
                macOverhead=M["mac_overhead_B"], ackBytes=M["ack_B"], ebBytes=M["eb_B"], pLoraSleep=Lo["p_sleep_W"],
                pLoraCad=Lo["p_cad_W"], tCad=Lo["t_cad_s"], cadPeriod=Lo["cad_period_s"], pStore=St["p_write_W"],
                storeRate=St["rate_Bps"], storeInit=St["init_s"], flushPeriod=St["flush_period_s"])
    with open(f"{A.out}/{name}-args.txt", "w") as f:
        f.write(" ".join(f"--{k}={v}" for k, v in args.items()) + "\n")
    summary = dict(map=name, H=A.H, rho=rho, plan_on=A.plan_on, seed=A.seed, devices=N, cameras=int(cam.sum()), sinks=int(sink.sum()),
                   cells=len(rows), link_cells=int(nlink.sum()), max_depth=int(depth.max()),
                   max_load_fps=float(load[parent >= 0].max()), max_cells_tx=int(nlink.max()),
                   max_cells_rx=int(rxc.max()), max_cells_device=int(np.bincount([r[0] for r in rows], minlength=N).max()),
                   median_J=float(np.median(tot)), max_J=float(tot.max()))
    json.dump(summary, open(f"{A.out}/{name}-plan.json", "w"), indent=1)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
