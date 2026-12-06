#!/bin/bash
# Rebuild the inputs of layer 2 in this container (the earlier outputs lived in another session's scratchpad): the 12 near-even
# maps of logs/2026-12-04_1538-algo-improve/levels.sh (disc placement only), cell building (p0_cells.py, channel seed 1) and the
# distributed CH choice (p0_ch.py), as in logs/2026-12-05_1610-p0-ch-dist. Usage: bash build.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/-home-user/fd83db84-4832-5a0e-be6a-d1201f4d6a60/scratchpad/forest
for a in "kego kego-w20" "algonquin algonquin-w20" "bausau bausau"; do set -- $a; site=$1; md=$2
  for lv in "816 35 105" "400 50 140" "200 70.71 200" "100 100 285"; do set -- $lv
    W=$S/pl-$site-$1-disc; rm -rf $W
    (cd uav-l2/tools && SIGDROP_R=$3 python3 forest_map.py ../../paper/j1/maps-forest/$md $W --domain --seed 1 --spacing $2 --place disc --strong 0.05 > /dev/null) || echo "map failed $site $1"
  done
done
out=$S/c-s1; rm -rf $out; mkdir -p $out
for rho in 816 400 200 100; do for site in kego algonquin bausau; do
  python3 paper/j1/analysis/p0_cells.py $S/pl-$site-$rho-disc $out --seed 1 > /dev/null || echo "cells failed $site $rho"
  python3 paper/j1/analysis/p0_ch.py $out pl-$site-$rho-disc $out > /dev/null || echo "ch failed $site $rho"
done; done
ls $out | sed -n 's/-cells.csv$//p' | wc -l
