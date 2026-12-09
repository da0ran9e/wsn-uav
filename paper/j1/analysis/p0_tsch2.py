"""Phase-0 plan of the scheduled (TSCH-like) MAC on the cells of p0_cells.py and the AI cells and assignment of algorithms 1-2
(p0_aicells3.py, p0_aiassign.py, or the same files written by the BS in ns-3, wsn-p0), for wsn-energy-bg (chatlog 496-497, N6).
p0_tsch.py does the same on the older p0_deploy.py and p0_ai.py; its schedule, cameras, link PRR and level-0 expectation are
reused unchanged, only the tree differs:

    python3 p0_tsch2.py WORK CELLS_DIR AI_DIR OUT [--map NAME] [--rho 1] [--seed 1] [--params energy_params.yaml]

- the tree of algorithm 3 (p0_aicost.py, --routes even): every cell's records go to the AI node of its AI cell along the cell
  path algorithm 3 builds inside the region; inside a cell, every device's parent is its next hop toward the cell's exit on
  the routing table of p0_cells.py (the CGW of the pair toward the next cell, or the CL in the AI cell, which is the AI
  node); the exit's parent is the CGW of the next cell on the other side of the pair;
- roles: AI node (the CL of an AI cell), CL, gateway (a CGW), CH (p0_ch.py's CH node, which also carries LoRa).
WORK: the forest_map.py folder (map.json: channel); CELLS_DIR: p0_cells.py's and p0_ch.py's files; AI_DIR: <map>-aiassign.csv and
<map>-aicells3-solver.csv (or <map>-aicells.csv). Writes in OUT what p0_tsch.py writes: <map>-devices.csv, <map>-cells.csv,
<map>-args.txt, <map>-plan.csv, <map>-plan.json.
"""
import argparse, collections, csv, json, math, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
import p0_tsch  # noqa: E402
from p0_aicost import cost, tables  # noqa: E402
from p0_ch import load  # noqa: E402


def tree(A, P):
    m, C = A.map, A.cells_dir.rstrip("/")
    summ, info, cells, adj, cand, _ = load(C, m)
    route, gw, members = tables(C, m)
    rows = list(csv.DictReader(open(f"{C}/{m}-nodes.csv")))
    N = len(rows)
    xy = np.array([(float(r["x"]), float(r["y"])) for r in rows])
    cell = [(int(r["q"]), int(r["r"])) for r in rows]
    path = f"{A.ai_dir}/{m}-aicells3-solver.csv"
    if not os.path.exists(path):
        path = f"{A.ai_dir}/{m}-aicells.csv"
    AI = sorted((int(r["q"]), int(r["r"])) for r in csv.DictReader(open(path)))
    x = {(int(r["q"]), int(r["r"])): (int(r["ai_q"]), int(r["ai_r"])) for r in csv.DictReader(open(f"{A.ai_dir}/{m}-aiassign.csv"))}
    tr = {}
    cost(C, m, AI, x, adj, info, summ["R"], "even", tree=tr)
    parent = np.full(N, -2)
    chops = np.zeros(N, int)
    for c, a in x.items():
        nxt = tr[c][0]
        if c == a:
            ex, up = int(info[a]["cl"]), -1
        else:
            ex, up = gw[(c, nxt)][0], gw[(c, nxt)][1]
        parent[ex] = up
        for j in members[c]:
            if j != ex:
                parent[j] = route[(j, ex)][0]
        h, k = c, 0
        while tr[h][0] is not None:
            h, k = tr[h][0], k + 1
        chops[members[c]] = k
    assert (parent >= -1).all(), "a device without a parent"
    role = np.array(["other"] * N, dtype=object)
    for (g1, g2, _) in gw.values():
        role[g1] = role[g2] = "gateway"
    for c in cells:
        role[int(info[c]["cl"])] = "CL"
    for a in AI:
        role[int(info[a]["cl"])] = "AI node"
    ch = [int(r["node"]) for r in csv.DictReader(open(f"{C}/{m}-ch.csv"))]
    for j in ch:
        role[j] = "CH"
    channel = json.load(open(f"{A.work}/map.json"))["channel"]
    prr = p0_tsch.link_prr(xy, channel, P, A.seed, True)
    cam = np.random.default_rng(A.seed).random(N) < P["vision"]["camera_share"]
    return m, prr, xy, cell, parent, chops, role, cam, set(ch), channel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work"); ap.add_argument("cells_dir"); ap.add_argument("ai_dir"); ap.add_argument("out")
    ap.add_argument("--map", default="pl-kego-200-disc")
    ap.add_argument("--rho", type=float, default=None, help="people per hour per camera (default: the parameters')")
    ap.add_argument("--seed", type=int, default=1, help="cameras, slot offsets, and the channel's shadowing (ns-3 --chanSeed)")
    ap.add_argument("--params", default=f"{HERE}/energy_params.yaml")
    A = ap.parse_args()
    P = p0_tsch.load_params(A.params)
    if A.rho is not None:
        P["traffic"]["rho_per_h"] = A.rho
    os.makedirs(A.out, exist_ok=True)
    name, prr, xy, cell, parent, chops, role, cam, CH, channel = tree(A, P)
    N = len(xy)
    nfrag = math.ceil(P["vision"]["record_B"] / P["mac"]["payload_B"])
    rho = P["traffic"]["rho_per_h"]
    load = cam * rho / 3600 * nfrag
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
    rows, nlink, children = p0_tsch.schedule(A, P, xy, cell, parent, load, q)
    sink = parent == -1
    lora = np.array([j in CH for j in range(N)])
    E = p0_tsch.expectation(P, parent, children, load, q, nlink, cam, sink, lora)
    tot = sum(E.values())
    ROLE = p0_tsch.ROLE
    with open(f"{A.out}/{name}-devices.csv", "w") as f:
        f.write("id,x,y,role,camera,parent,lora,sink\n")
        for j in range(N):
            f.write(f"{j},{xy[j,0]:.2f},{xy[j,1]:.2f},{ROLE[role[j]]},{int(cam[j])},{int(parent[j])},{int(lora[j])},{int(sink[j])}\n")
    with open(f"{A.out}/{name}-cells.csv", "w") as f:
        f.write("dev,offset,choff,type,peer\n")
        f.writelines(f"{a},{b},{c},{t},{p}\n" for a, b, c, t, p in rows)
    rxc = np.zeros(N, int)
    for p, chl in children.items():
        rxc[p] = nlink[chl].sum()
    with open(f"{A.out}/{name}-plan.csv", "w") as f:
        f.write("id,role,camera,sink,parent,depth,cell_hops,prr,load_fps,cells_tx,cells_rx,children," +
                ",".join(f"{k}_J" for k in E) + ",total_J\n")
        for j in range(N):
            f.write(f"{j},{ROLE[role[j]]},{int(cam[j])},{int(sink[j])},{int(parent[j])},{depth[j]},{chops[j]},{q[j]:.4f},"
                    f"{load[j]:.6g},{nlink[j]},{rxc[j]},{len(children.get(j, []))}," +
                    ",".join(f"{E[k][j]:.3f}" for k in E) + f",{tot[j]:.3f}\n")
    Pr, S, M, Vi, Lo, St, Bo, C, Bt = (P[k] for k in ("radio", "soc", "mac", "vision", "lora", "store", "board", "channel",
                                                       "battery"))
    args = dict(chanSeed=A.seed, pl0=channel["pl0"], exp=channel["n"], sigma=channel["sigma"], coherence=C["coherence_s"],
                ricianK=C["rician_K"], maxLoss=C["max_loss_dB"], txPower=Pr["tx_power_dBm"], sens=Pr["sens_dBm"],
                iRx=Pr["i_rx_A"], iTx=Pr["i_tx_A"], iTxIdle=Pr["i_txidle_A"], iStartup=Pr["i_startup_A"],
                batteryJ=Bt["usable_J"], voltage=Bt["voltage_V"], pStandby=S["p_standby_W"], pActive=S["p_active_W"],
                cpuTx=S["cpu_tx_s"], cpuRx=S["cpu_rx_s"], cpuCheck=S["cpu_check_s"], pFloorCamera=Bo["p_floor_camera_W"],
                pFloorSensor=Bo["p_floor_sensor_W"], pVision=Vi["p_on_W"], tPerson=Vi["t_person_s"],
                tFalse=Vi["t_false_s"], falseRate=Vi["false_per_h"], recordBytes=Vi["record_B"], rho=rho,
                payload=M["payload_B"], frameLen=M["frame_len"], maxRetries=M["max_retries"], queueCap=M["queue_cap"],
                macOverhead=M["mac_overhead_B"], ackBytes=M["ack_B"], ebBytes=M["eb_B"], pLoraSleep=Lo["p_sleep_W"],
                pLoraCad=Lo["p_cad_W"], tCad=Lo["t_cad_s"], cadPeriod=Lo["cad_period_s"], pStore=St["p_write_W"],
                storeRate=St["rate_Bps"], storeInit=St["init_s"], flushPeriod=St["flush_period_s"])
    with open(f"{A.out}/{name}-args.txt", "w") as f:
        f.write(" ".join(f"--{k}={v}" for k, v in args.items()) + "\n")
    summary = dict(map=name, rho=rho, seed=A.seed, devices=N, cameras=int(cam.sum()), sinks=int(sink.sum()),
                   cells=len(rows), link_cells=int(nlink.sum()), max_depth=int(depth.max()),
                   max_load_fps=float(load[parent >= 0].max()), max_cells_tx=int(nlink.max()),
                   max_cells_rx=int(rxc.max()), max_cells_device=int(np.bincount([r[0] for r in rows], minlength=N).max()),
                   median_J=float(np.median(tot)), max_J=float(tot.max()))
    json.dump(summary, open(f"{A.out}/{name}-plan.json", "w"), indent=1)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
