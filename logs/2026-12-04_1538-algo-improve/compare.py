"""Table of the p0_cells.py summaries for the three prior weights (chatlog 463). Usage: python3 compare.py CELLS_DIR"""
import glob, json, os, sys
rows = {}
for f in sorted(glob.glob(f"{sys.argv[1]}/prior*-pl-*-cells.json")):
    pr, m = os.path.basename(f).split("-", 1)
    rows.setdefault(m[3:-16], {})[pr[5:]] = json.load(open(f))
print(f"{'map':16s} prior etxerr(med/p90)  CL_true(med/p90)  central_true(med/p90)  CLstrong  CLcentroid  hopsCL hopsGW  "
      f"cgw_q  cgw_m  frames(all/cover) covered  CH(was_cl/K) sizes conn")
for m in sorted(rows, key=lambda m: (m.split("-")[0], -int(m.split("-")[1]))):
    for pr, s in sorted(rows[m].items(), key=lambda t: (t[0] == 'auto', t[0].zfill(4))):
        c, f = s["cl"], s["frames"]
        print(f"{m:16s} {pr:>4s}  {s['links']['etx_error']['median']:.3f}/{s['links']['etx_error']['p90']:.3f}   "
              f"{c['true_ratio']['median']:.3f}/{c['true_ratio']['p90']:.3f}       {c['central_true_ratio']['median']:.3f}/{c['central_true_ratio']['p90']:.3f}"
              f"            {c['strong_share']:.2f}     {c['to_centroid_m']['median']:5.1f}     {s['hops_to_cl']['max']}      {s['hops_to_cgw']['max']}    "
              f"{s['cgw']['quality_median']:.2f}  {s['cgw']['metres_median']:5.1f}  {f['per_node_all']:5.1f}/{f['per_node']:5.1f}     {f['cover_reaches_all']}   "
              f"{s['ch']['was_cl']}/{s['ch']['clusters']}  {s['ch']['sizes']} {s['ch']['connected']}")
