#!/bin/bash
# Chatlog 466: the AI choice of chatlog 464-465 (p0_ai.py --cells) on the cells and clusters of c466-s1 (ids by cell,
# channel seed 1, CH choice of chatlog 466). Usage: bash ai.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/s/300327426531/scratchpad
rm -rf $S/forest/ai-466 && mkdir -p $S/forest/ai-466
for rho in 816 400 200 100; do for site in kego algonquin bausau; do
  python3 paper/j1/analysis/p0_ai.py $S/forest/pl-$site-$rho-disc $S/forest/ai-466 --cells $S/forest/c466-s1 > /dev/null &
done; wait; done
python3 - <<'PY'
import csv
S = "/tmp/claude-0/s/300327426531/scratchpad/forest"
for rho in (816, 400, 200, 100):
    row = []
    for site in ("kego", "algonquin", "bausau"):
        r = {x["variant"]: x for x in csv.DictReader(open(f"{S}/ai-466/p0ai-pl-{site}-{rho}-disc.csv")) if x["H"] == "5"}
        row.append(f"{site} global {r['global']['ai']} cluster {r['cluster']['ai']} on_ch {r['global']['ai_on_ch']} busy {100 * float(r['global']['busy_rho5']):.1f}%")
    print(rho, " | ".join(row))
PY
