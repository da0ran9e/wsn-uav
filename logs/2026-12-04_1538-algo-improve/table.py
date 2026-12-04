"""Rows of the evaluation table of P0-DEV section 8.7 (chatlog 463): per density, the range over the three sites.
Usage: python3 table.py CELLS_DIR CH_BEFORE.md CH_AFTER.md FOREST_DIR"""
import csv, json, re, sys
sys.path[:0] = ["/home/user/wsn-uav/uav-l2/tools"]
C, LB, LA, FW = sys.argv[1:5]
SITES, RHOS = ("kego", "algonquin", "bausau"), (816, 400, 200, 100)
J = lambda pr, s, r: json.load(open(f"{C}/prior{pr}-pl-{s}-{r}-disc-cells.json"))
pat = re.compile(r"pl-(\w+)-(\d+)-disc\s+n\s+\d+ K\s+\d+ cap\s+(\d+) floor\s+\d+ sizes (\d+)-(\d+) rounds\s+(\d+)")
B = {(m[1], int(m[2])): m.groups()[2:] for m in pat.finditer(open(LB).read())}
A = {(m[1], int(m[2])): m.groups()[2:] for m in pat.finditer(open(LA).read())}
rng = lambda v, f="{:.2f}": (f.format(min(v)) if f.format(min(v)) == f.format(max(v)) else f"{f.format(min(v))}–{f.format(max(v))}").replace(".", ",")
for r in RHOS:
    def g(pr, *k):
        out = []
        for s in SITES:
            v = J(pr, s, r)
            for x in k:
                v = v[x]
            out.append(v)
        return out
    print(f"| {r} | {rng(g('0', 'links', 'etx_error', 'p90'))} → {rng(g('auto', 'links', 'etx_error', 'p90'))} "
          f"| {rng(g('0', 'cl', 'central_true_ratio', 'p90'))} → {rng(g('auto', 'cl', 'central_true_ratio', 'p90'))} "
          f"| {rng(g('0', 'cl', 'true_ratio', 'median'))} → {rng(g('auto', 'cl', 'true_ratio', 'median'))} "
          f"| {rng(g('auto', 'cl', 'true_ratio_ch_cells', 'median'))} "
          f"| {rng(g('auto', 'frames', 'per_node_all'), '{:.0f}')} → {rng(g('auto', 'frames', 'per_node'), '{:.0f}')} "
          f"| {', '.join(f'{B[(s, r)][1]}–{B[(s, r)][2]}' for s in SITES)} → {', '.join(f'{A[(s, r)][1]}–{A[(s, r)][2]}' for s in SITES)} "
          f"(cap {', '.join(A[(s, r)][0] for s in SITES)}) |")
# checks: CH in its cluster, medoid cell in its cluster, all clusters connected, every advertisement reached every node
for s in SITES:
    for r in RHOS:
        j = J("auto", s, r)
        own = {(int(x["q"]), int(x["r"])): int(x["cluster"]) for x in csv.DictReader(open(f"{FW}/pl-{s}-{r}-disc/clusters.csv"))}
        ch = list(csv.DictReader(open(f"{FW}/cells-priorauto/pl-{s}-{r}-disc-ch.csv")))
        ok = all(own[(int(x["q"]), int(x["r"]))] == int(x["cluster"]) for x in ch)
        print(s, r, "ch_in_cluster", ok, j["ch"]["all_in_cluster"], "connected", j["ch"]["connected"], "covered", j["frames"]["cover_reaches_all"],
              "split", j["split_cells"], "hops_cl", j["hops_to_cl"]["max"], "hops_cgw", j["hops_to_cgw"]["max"], "unreached", j["hops_to_cl"]["unreached"], j["hops_to_cgw"]["unreached"],
              "was_cl", j["ch"]["was_cl"], "K", j["ch"]["clusters"], "ch_cells_p90", j["cl"]["true_ratio_ch_cells"]["p90"], "report/node", round(j["frames"]["report_frames"] / j["nodes"], 2))
