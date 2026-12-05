#!/bin/bash
# Chatlog 467, cell building alone, seed 1, 12 maps. (a) CL rule: strong nodes eligible within (1 + s) of the least mean ETX,
# s = 0.1 (as before), 0.2, 0.3, 0.5. (b) neighbour report: all neighbours, or the 2 or 3 heard most per adjacent cell, with
# --loss. Usage: bash grid1.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/s/300327426531/scratchpad
for s in 0.1 0.2 0.3 0.5; do
  out=$S/forest/g467-ns$s; rm -rf $out
  for rho in 816 400 200 100; do for site in kego algonquin bausau; do
    python3 paper/j1/analysis/p0_cells.py $S/forest/pl-$site-$rho-disc $out --seed 1 --near-strong $s > /dev/null &
  done; wait; done
done
for m in 0 2 3; do
  out=$S/forest/g467-rb$m; rm -rf $out
  for rho in 816 400 200 100; do for site in kego algonquin bausau; do
    python3 paper/j1/analysis/p0_cells.py $S/forest/pl-$site-$rho-disc $out --seed 1 --loss --report-best $m > /dev/null &
  done; wait; done
done
python3 - <<'PY'
import csv, glob, json
import numpy as np
S = "/tmp/claude-0/s/300327426531/scratchpad/forest"
print("(a) near-strong | rho: CL strong share (all cells / cells with a strong node), CL true ratio median, p90")
for s in ("0.1", "0.2", "0.3", "0.5"):
    out = []
    for rho in (816, 400, 200, 100):
        rows = [r for f in glob.glob(f"{S}/g467-ns{s}/pl-*-{rho}-disc-cells.csv") for r in csv.DictReader(open(f))]
        tr = np.array([float(r["true_ratio"]) for r in rows])
        cand = [r for r in rows if int(r["strong"]) > 0]
        out.append(f"{rho}: {np.mean([int(r['cl_strong']) for r in rows]):.2f}/{np.mean([int(r['cl_strong']) for r in cand]):.2f} "
                   f"{np.median(tr):.3f} {np.percentile(tr, 90):.3f}")
    print(s, " | ".join(out))
print("(b) report-best (with --loss) | rho: report frames per node, total frames per node, pairs without CGW, CGW quality median, metres median, backup share, links lost %")
for m in ("0", "2", "3"):
    out = []
    for rho in (816, 400, 200, 100):
        J = [json.load(open(f)) for f in glob.glob(f"{S}/g467-rb{m}/pl-*-{rho}-disc-cells.json")]
        rf = np.mean([j["loss"]["report_frames"] / j["nodes"] for j in J]); tot = np.mean([j["loss"]["per_node"] for j in J])
        nog = sum(j["cgw"]["adjacent_pairs"] - j["cgw"]["with_cgw"] for j in J)
        q = np.mean([j["cgw"]["quality_median"] for j in J]); mt = np.mean([j["cgw"]["metres_median"] for j in J])
        bk = min(j["resilience"]["cgw_pairs_with_backup"] / j["resilience"]["cgw_pairs"] for j in J)
        lost = np.mean([j["loss"]["links_lost_with_reports"] / (j["loss"]["links_lost_with_reports"] + j["links"]["usable"]) for j in J])
        bad = sum(j["loss"]["nodes_missing_an_advertisement"] + j["loss"]["cells_cl_differs"] + j["loss"]["node_cgw_misses"] + j["split_cells"] for j in J)
        out.append(f"{rho}: {rf:.2f} {tot:.1f} {nog} {q:.2f} {mt:.0f} {bk:.3f} {100 * lost:.0f}% bad {bad}")
    print(m, " | ".join(out))
PY
