#!/bin/bash
# Phase 0 with AI nodes of type (b) (battery, low-power AI chip, any cell; chatlog 449) on the three S1 forest maps: map, deploy,
# tour (mission.py --phase0), then cc_select.py with every cell allowed for H = 3, 4, 5, 6, 8, 10 cells, rho = 1 person/h per
# camera, umax 0.1; and the sunny-only variant (sky >= 0.25, H = 5) for reference, after the sky-rule fix of forest_map.py.
# Usage: run.sh SITE BOX   (one site per process; run.sh writes $SITE.md-style output on stdout)
cd /home/user/wsn-uav
export SIGDROP_R=105
S=$1; B=$2; W=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/p0b-$S
python3 uav-l2/tools/mission.py --forest paper/j1/maps-forest/$S --box $B --seed 1 --bin /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/k9/NEWBIN-S1 --phase0 \
  --windowKB 400 --windowAt crit --critRing domain --axeNear --env r100 --work $W 2>&1 | grep -E "^forest map|^tour" | cut -c1-160
for h in 3 4 5 6 8 10; do
  echo "== all cells, H $h"
  python3 paper/j1/analysis/cc_select.py $W /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/ccb-$S-h$h --rho 1 --umax 0.1 --hmax $h 2>&1 | grep -E "^\| 0" | cut -c1-200
done
echo "== sunny only (sky >= 0.25), H 5"
python3 paper/j1/analysis/cc_select.py $W /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/ccb-$S-sun --rho 1 --umax 0.1 --hmax 5 --cand $W/sky.csv --sun 0.25 2>&1 | grep -E "^\| 0|none" | cut -c1-200
