#!/bin/bash
# Chatlog 466: what the two loss safeguards buy. p0_cells.py --loss, channel seed 1, on the 12 near-even maps, with the
# neighbour report sent once or twice and with 0 or 3 rounds of repair after the flood. Usage: bash ablation.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/s/300327426531/scratchpad
for rp in "1 0" "2 0" "1 3" "2 3"; do set -- $rp
  out=$S/forest/abl-r$1-p$2; rm -rf $out
  for rho in 816 400 200 100; do for site in kego algonquin bausau; do
    python3 paper/j1/analysis/p0_cells.py $S/forest/pl-$site-$rho-disc $out --loss --reports $1 --repair $2 > /dev/null &
  done; wait; done
done
python3 - <<'PY'
import glob, json
S = "/tmp/claude-0/s/300327426531/scratchpad/forest"
print("reports repair rho | links_lost% split_cells unreached nodes_missing_adv cells_CL_differs CGW_misses frames/node")
for rp in ("r1-p0", "r2-p0", "r1-p3", "r2-p3"):
    for rho in (816, 400, 200, 100):
        J = [json.load(open(f)) for f in glob.glob(f"{S}/abl-{rp}/pl-*-{rho}-disc-cells.json")]
        L = [j["loss"] for j in J]
        lost = [100 * l["links_lost_with_reports"] / (l["links_lost_with_reports"] + j["links"]["usable"]) for l, j in zip(L, J)]
        print(f"{rp[1]} {rp[4]} {rho:4d} | {min(lost):.1f}-{max(lost):.1f} {sum(j['split_cells'] for j in J)} "
              f"{sum(j['hops_to_cl']['unreached'] + j['hops_to_cgw']['unreached'] for j in J)} "
              f"{sum(l['nodes_missing_an_advertisement'] for l in L)} {sum(l['cells_cl_differs'] for l in L)} "
              f"{sum(l['node_cgw_misses'] for l in L)} {min(l['per_node'] for l in L)}-{max(l['per_node'] for l in L)}")
PY
