#!/bin/bash
# Phase 0 on the three S1 forest maps (chatlog 448): map, deploy, tour (mission.py --phase0, no ns-3 pass or River), then the
# AI cells of (P0) by cc_select.py with every cell allowed and with sunny cells only (sky share >= 0.25), forest background
# flow rho = 1 and 5 people per hour per camera, umax 0.1, hmax 5.
cd /home/user/wsn-uav
export SIGDROP_R=105
for x in "kego 6" "algonquin 6" "bausau 5.3"; do
  set -- $x
  W=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/p0-$1
  python3 uav-l2/tools/mission.py --forest paper/j1/maps-forest/$1 --box $2 --seed 1 --bin /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/k9/NEWBIN-S1 --phase0 \
    --windowKB 400 --windowAt crit --critRing domain --axeNear --env r100 --work $W 2>&1 | grep -E "^forest map|^tour" | cut -c1-150
  python3 paper/j1/analysis/cc_select.py $W /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/cc-$1-all --rho 1,5 --umax 0.1 --hmax 5 2>&1 | grep -E "^\| 0|Candidates|Check" | cut -c1-220
  python3 paper/j1/analysis/cc_select.py $W /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/cc-$1-sun --rho 1,5 --umax 0.1 --hmax 5 --cand $W/sky.csv --sun 0.25 2>&1 | grep -E "^\| 0|Candidates|Check|Error|error" | cut -c1-260
done
