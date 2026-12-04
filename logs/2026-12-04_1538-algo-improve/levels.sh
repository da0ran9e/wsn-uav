#!/bin/bash
# Maps at four densities (chatlog 459): 816, 400, 200, 100 nodes per km2 of land (spacing 35, 50, 70.71, 100 m), R by the rule
# of g2g_forest.radius (105, 140, 200, 285 m), placed uniformly or near-evenly (--place disc, kappa 0.7), 5 % strong nodes, the
# CHs chosen among them (--strong 0.05). Then the mesh checks of p0_place.py. Usage: bash levels.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad
for a in "kego kego-w20" "algonquin algonquin-w20" "bausau bausau"; do set -- $a; site=$1; md=$2
  for lv in "816 35 105" "400 50 140" "200 70.71 200" "100 100 285"; do set -- $lv
    for pl in uniform disc; do
      W=$S/forest/pl-$site-$1-$pl; rm -rf $W
      (cd uav-l2/tools && SIGDROP_R=$3 python3 forest_map.py ../../paper/j1/maps-forest/$md $W --domain --seed 1 --spacing $2          --place $pl --strong 0.05 | cut -c1-150)
    done
  done
done
python3 paper/j1/analysis/p0_place.py logs/2026-12-04_1538-algo-improve/levels.json $S/forest/pl-*-*-*
