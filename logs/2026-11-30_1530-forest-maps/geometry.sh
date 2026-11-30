#!/bin/bash
# The three S1 forest maps at R = 105 m (VD 1.5, DL 10 dB, 816 nodes/km^2; g2g_forest.py) through mission.py up to the tour
# (--geometry: map, deploy, tour; no ns-3 pass or River), and their figures (forest_map.py --fig, same seed and box: the same map).
cd /home/user/wsn-uav
export SIGDROP_R=105
for x in "kego 6" "algonquin 6" "bausau 5.3"; do
  set -- $x
  python3 uav-l2/tools/mission.py --forest paper/j1/maps-forest/$1 --box $2 --seed 1 --bin /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/k9/NEWBIN-S1 --geometry \
    --windowKB 400 --windowAt crit --critRing domain --axeNear --env r100 --work /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/$1-R105-s1 2>&1 | grep -v "^  " | tail -4
  (cd uav-l2/tools && python3 forest_map.py ../../paper/j1/maps-forest/$1 /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/fig-$1 --box $2 --seed 1 \
    --fig ../../paper/j1/figures/forest-$1-R105.png | tail -1)
  cat /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/$1-R105-s1/forest.json | tr -d '\n' | tr -s ' '; echo
done
