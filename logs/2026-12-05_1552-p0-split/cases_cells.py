"""Chatlog 467: table of the cell-building runs (cases_cells.sh), per density over 3 sites x 5 channel seeds, without and with
frame loss; cell building alone (no clusters). Usage: python3 cases_cells.py CELLS_JSON_DIR"""
import glob, json, re, sys
rows = []
for f in glob.glob(f"{sys.argv[1]}/c467*-s*-pl-*-cells.json"):
    m = re.match(r".*/c467(L?)-s(\d+)-pl-(\w+)-(\d+)-disc-cells\.json", f)
    rows.append(dict(loss=m[1] == "L", rho=int(m[4]), j=json.load(open(f))))
rng = lambda v: f"{min(v):g}" if min(v) == max(v) else f"{min(v):g}-{max(v):g}"
print("rho  loss runs | split_cells unreached(CL,CGW) | pairs_noCGW graph_pieces | frames/node report_frames/node | CL_true_ratio_med "
      "CL_strong(all, cells_with_strong) | CL_cut_vertex_cells CGW_backup_share | links_lost% nodes_missing_adv cells_CL_differs CGW_misses")
for rho in (816, 400, 200, 100):
    for loss in (False, True):
        R = [r["j"] for r in rows if r["rho"] == rho and r["loss"] == loss]
        fr = [j["loss"]["per_node"] if loss else j["frames"]["per_node"] for j in R]
        rep = [j["loss"]["report_frames"] / j["nodes"] if loss else j["frames"]["report_frames"] / j["nodes"] for j in R]
        line = (f"{rho:<4d} {'yes' if loss else 'no ':3s}  {len(R):3d} | {sum(j['split_cells'] for j in R):3d} "
                f"{sum(j['hops_to_cl']['unreached'] for j in R)},{sum(j['hops_to_cgw']['unreached'] for j in R)} | "
                f"{rng([j['cgw']['adjacent_pairs'] - j['cgw']['with_cgw'] for j in R])} {max(j['cgw']['graph_pieces'] for j in R)} | "
                f"{rng(fr)} {min(rep):.1f}-{max(rep):.1f} | {rng([j['cl']['true_ratio']['median'] for j in R])} "
                f"{rng([j['cl']['strong_share'] for j in R])} | "
                f"{sum(j['resilience']['cl_cut_vertex_cells'] for j in R)} "
                f"{min(j['resilience']['cgw_pairs_with_backup'] / j['resilience']['cgw_pairs'] for j in R):.3f}")
        if loss:
            L = [j["loss"] for j in R]
            line += (f" | {rng([round(100 * l['links_lost_with_reports'] / (l['links_lost_with_reports'] + j['links']['usable']), 1) for l, j in zip(L, R)])} "
                     f"{sum(l['nodes_missing_an_advertisement'] for l in L)} {sum(l['cells_cl_differs'] for l in L)} {sum(l['node_cgw_misses'] for l in L)}")
        print(line)
