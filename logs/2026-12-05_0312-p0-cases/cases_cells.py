"""Chatlog 466: table of the cell-building runs (cases_cells.sh), per density over 3 sites x 5 channel seeds, without and with
frame loss. Usage: python3 cases_cells.py CELLS_JSON_DIR"""
import glob, json, math, re, sys
rows = []
for f in glob.glob(f"{sys.argv[1]}/c466*-s*-pl-*-cells.json"):
    m = re.match(r".*/c466(L?)-s(\d+)-pl-(\w+)-(\d+)-disc-cells\.json", f)
    j = json.load(open(f))
    rows.append(dict(loss=m[1] == "L", seed=int(m[2]), site=m[3], rho=int(m[4]), j=j))
rng = lambda v: f"{min(v):g}" if min(v) == max(v) else f"{min(v):g}-{max(v):g}"
print("rho  loss runs | split_cells unreached(CL,CGW) | pairs_noCGW graph_pieces no_cluster | sizes_ok clusters_connected rounds "
      "| frames/node | CL_true_ratio_med CL_strong | CL_cut_vertex_cells CGW_backup_share | links_lost% nodes_missing_adv cells_CL_differs CGW_misses")
for rho in (816, 400, 200, 100):
    for loss in (False, True):
        R = [r["j"] for r in rows if r["rho"] == rho and r["loss"] == loss]
        ch = [j["ch"] for j in R]
        n = [j["cells"] for j in R]
        sizes_ok = sum(c["sizes"][1] - c["sizes"][0] <= 1 for c in ch)
        fr = [j["loss"]["per_node"] if loss else j["frames"]["per_node"] for j in R]
        line = (f"{rho:<4d} {'yes' if loss else 'no ':3s}  {len(R):3d} | {sum(j['split_cells'] for j in R):3d} "
                f"{sum(j['hops_to_cl']['unreached'] for j in R)},{sum(j['hops_to_cgw']['unreached'] for j in R)} | "
                f"{rng([c['pairs_without_cgw'] for c in ch])} {max(c['cgw_graph_pieces'] for c in ch)} {sum(c['cells_without_cluster'] for c in ch)} | "
                f"{sizes_ok}/{len(R)} {all(c['connected'] for c in ch)} {rng([c['rounds'] for c in ch])} | {rng(fr)} | "
                f"{rng([j['cl']['true_ratio']['median'] for j in R])} {rng([j['cl']['strong_share'] for j in R])} | "
                f"{sum(j['resilience']['cl_cut_vertex_cells'] for j in R)} "
                f"{min(j['resilience']['cgw_pairs_with_backup'] / j['resilience']['cgw_pairs'] for j in R):.3f}")
        if loss:
            L = [j["loss"] for j in R]
            line += (f" | {rng([round(100 * l['links_lost_with_reports'] / (l['links_lost_with_reports'] + j['links']['usable']), 1) for l, j in zip(L, R)])} "
                     f"{sum(l['nodes_missing_an_advertisement'] for l in L)} {sum(l['cells_cl_differs'] for l in L)} {sum(l['node_cgw_misses'] for l in L)}")
        print(line)
