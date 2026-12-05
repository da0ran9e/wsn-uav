#!/bin/bash
# Chatlog 467 part 2: the distributed CH choice (p0_ch.py, defaults: size from 2.08 km2, --small 0.5, --iters 0) on the cells of
# the 12 near-even maps, channel seeds 1-5; outputs go next to the cells (so p0_ai.py --cells finds them), summaries to ch/.
# Usage: bash ch.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/s/300327426531/scratchpad/forest
L=logs/2026-12-05_1610-p0-ch-dist
mkdir -p $L/ch
for seed in 1 2 3 4 5; do
  for rho in 816 400 200 100; do for site in kego algonquin bausau; do
    m=pl-$site-$rho-disc
    python3 paper/j1/analysis/p0_ch.py $S/c467ch-s$seed $m $S/c467ch-s$seed > /dev/null || echo "failed: $seed $m"
    cp $S/c467ch-s$seed/$m-ch.json $L/ch/c467ch-s$seed-$m-ch.json
  done; done
done
python3 - <<'PY'
import glob, json, collections, numpy as np
v = collections.defaultdict(list)
for f in glob.glob("logs/2026-12-05_1610-p0-ch-dist/ch/*.json"):
    j = json.load(open(f)); v[int(j["map"].split("-")[2])].append(j)
for rho in sorted(v, reverse=True):
    J = v[rho]
    print(rho, "runs", len(J), "clusters", round(np.mean([j["clusters"] for j in J]), 1), "CH is CL", sum(j["ch_is_cl"] for j in J), "/", sum(j["clusters"] for j in J),
          "hops", round(np.mean([j["hops_mean"] for j in J]), 2), "frames/node", round(np.mean([j["frames_per_node"] for j in J]), 2),
          "msgs/cell", round(np.mean([j["msgs_per_cell"] for j in J]), 1), "frames per cell hop", round(np.mean([j["frames_per_cell_hop"] for j in J]), 2),
          "rounds", {k: round(np.mean([j["cost"].get(k, 0) for j in J]), 1) for k in ("seed_rounds", "wave_rounds", "dissolve_rounds", "balance_rounds")})
PY
