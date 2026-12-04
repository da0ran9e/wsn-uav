#!/bin/bash
# deploy-bin (old CL/CH rule) through mission.py --phase0 on the three terrain-bounded maps (chatlog 458), then p0_deploy.py
# (CL by ETX, CH at the cluster's centre cell). The map stage is skipped: forest/dom-<site> already holds forest_map.py --domain.
cd /home/user/wsn-uav
export SIGDROP_R=105
S=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad
for a in "kego kego-w20" "algonquin algonquin-w20" "bausau bausau"; do set -- $a
  W=$S/forest/dom-$1
  python3 uav-l2/tools/mission.py --forest paper/j1/maps-forest/$2 --domain --seed 1 --bin $S/k9/NEWBIN-S1 --phase0 --work $W 2>&1     | grep -E "^forest map|^bearings|rror" | cut -c1-140
  ls $W/c*-nodes-s35.csv | wc -l
  python3 paper/j1/analysis/p0_deploy.py $W $S/forest/domdep
done
