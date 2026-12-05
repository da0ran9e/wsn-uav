#!/bin/bash
# Baseline in the new container, with the code of commit 6f929dbe (before chatlog 465): the old modes of forest_map.py (box
# and terrain domain, no CH candidates), the 24 maps of chatlog 459-463 with p0_place.py, p0_cells.py --prior auto on the 12
# near-even maps, p0_ai.py without and with --cells. Usage: bash base.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/s/300327426531/scratchpad
D=logs/2026-12-05_0256-ch-cgw
mkdir -p $S/forest
for a in "kego 6" "algonquin 6" "bausau 5.3"; do set -- $a
  (cd uav-l2/tools && SIGDROP_R=105 python3 forest_map.py ../../paper/j1/maps-forest/$1 $S/forest/base-box-$1 --box $2 --seed 1 > /dev/null)
done
for a in "kego kego-w20" "algonquin algonquin-w20" "bausau bausau"; do set -- $a
  (cd uav-l2/tools && SIGDROP_R=105 python3 forest_map.py ../../paper/j1/maps-forest/$2 $S/forest/base-dom-$1 --domain --seed 1 > /dev/null)
done
for a in "kego kego-w20" "algonquin algonquin-w20" "bausau bausau"; do set -- $a; site=$1; md=$2
  for lv in "816 35 105" "400 50 140" "200 70.71 200" "100 100 285"; do set -- $lv
    for pl in uniform disc; do
      W=$S/forest/pl-$site-$1-$pl; rm -rf $W
      (cd uav-l2/tools && SIGDROP_R=$3 python3 forest_map.py ../../paper/j1/maps-forest/$md $W --domain --seed 1 --spacing $2 \
         --place $pl --strong 0.05 > /dev/null)
    done
  done
done
python3 paper/j1/analysis/p0_place.py $D/levels.json $S/forest/pl-*-*-* > /dev/null
if cmp -s $D/levels.json logs/2026-12-04_1538-algo-improve/levels.json; then echo "levels.json: same as log 1538"; else echo "levels.json: differs from log 1538"; fi
for site in kego algonquin bausau; do for rho in 816 400 200 100; do
  python3 paper/j1/analysis/p0_cells.py $S/forest/pl-$site-$rho-disc $S/forest/cells-base --prior auto --seed 1 > /dev/null &
done; wait; done
n=0; for f in $S/forest/cells-base/*-cells.json; do
  cmp -s $f logs/2026-12-04_1538-algo-improve/cells/priorauto-$(basename $f) && n=$((n+1)); done
echo "p0_cells summaries same as log 1538: $n of 12"
mkdir -p $S/forest/ai-base-legacy $S/forest/ai-base
for rho in 816 400 200 100; do for site in kego algonquin bausau; do
  python3 paper/j1/analysis/p0_ai.py $S/forest/pl-$site-$rho-disc $S/forest/ai-base-legacy > /dev/null &
  python3 paper/j1/analysis/p0_ai.py $S/forest/pl-$site-$rho-disc $S/forest/ai-base --cells $S/forest/cells-base > /dev/null &
done; wait; done
ls $S/forest/ai-base-legacy | wc -l; ls $S/forest/ai-base | wc -l
