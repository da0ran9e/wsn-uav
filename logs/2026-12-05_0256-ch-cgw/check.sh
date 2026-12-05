#!/bin/bash
# Chatlog 465: after partition.py takes the pairs without a CGW (cut) and p0_cells.py runs the CH choice on the CGW graph.
#  1 forest_map.py (old modes and the 24 maps with CH candidates) must write what it wrote before, byte for byte;
#  2 p0_cells.py on the 12 near-even maps: at 816 and 400 per km2 (every adjacent pair has a CGW) the cells, CGW, CH and
#    routing files must match the baseline byte for byte;
#  3 p0_ai.py without --cells must match the baseline; with --cells it reads the new clusters.
# Usage: bash check.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/s/300327426531/scratchpad
same=0; diff=0
cmpdir() { for f in $(cd $1 && ls); do if cmp -s $1/$f $2/$f; then same=$((same+1)); else diff=$((diff+1)); echo "differs: $1/$f"; fi; done; }
for a in "kego 6" "algonquin 6" "bausau 5.3"; do set -- $a
  rm -rf $S/forest/chk-box-$1
  (cd uav-l2/tools && SIGDROP_R=105 python3 forest_map.py ../../paper/j1/maps-forest/$1 $S/forest/chk-box-$1 --box $2 --seed 1 > /dev/null)
  cmpdir $S/forest/chk-box-$1 $S/forest/base-box-$1
done
for a in "kego kego-w20" "algonquin algonquin-w20" "bausau bausau"; do set -- $a
  rm -rf $S/forest/chk-dom-$1
  (cd uav-l2/tools && SIGDROP_R=105 python3 forest_map.py ../../paper/j1/maps-forest/$2 $S/forest/chk-dom-$1 --domain --seed 1 > /dev/null)
  cmpdir $S/forest/chk-dom-$1 $S/forest/base-dom-$1
done
for a in "kego kego-w20" "algonquin algonquin-w20" "bausau bausau"; do set -- $a; site=$1; md=$2
  for lv in "816 35 105" "400 50 140" "200 70.71 200" "100 100 285"; do set -- $lv
    for pl in uniform disc; do
      W=$S/forest/chk-pl-$site-$1-$pl; rm -rf $W
      (cd uav-l2/tools && SIGDROP_R=$3 python3 forest_map.py ../../paper/j1/maps-forest/$md $W --domain --seed 1 --spacing $2 \
         --place $pl --strong 0.05 > /dev/null)
      cmpdir $W $S/forest/pl-$site-$1-$pl
    done
  done
done
echo "1 forest_map.py: identical $same, different $diff"
rm -rf $S/forest/cells-465
for site in kego algonquin bausau; do for rho in 816 400 200 100; do
  python3 paper/j1/analysis/p0_cells.py $S/forest/pl-$site-$rho-disc $S/forest/cells-465 --prior auto --seed 1 > /dev/null &
done; wait; done
same=0; diff=0
for site in kego algonquin bausau; do for rho in 816 400; do for k in cells cgw ch routes; do
  f=pl-$site-$rho-disc-$k.csv
  if cmp -s $S/forest/cells-465/$f $S/forest/cells-base/$f; then same=$((same+1)); else diff=$((diff+1)); echo "differs: $f"; fi
done; done; done
echo "2 p0_cells.py at 816 and 400 per km2: identical $same, different $diff"
rm -rf $S/forest/ai-465-legacy $S/forest/ai-465 && mkdir -p $S/forest/ai-465-legacy $S/forest/ai-465
for rho in 816 400 200 100; do for site in kego algonquin bausau; do
  python3 paper/j1/analysis/p0_ai.py $S/forest/pl-$site-$rho-disc $S/forest/ai-465-legacy > /dev/null &
  python3 paper/j1/analysis/p0_ai.py $S/forest/pl-$site-$rho-disc $S/forest/ai-465 --cells $S/forest/cells-465 > $S/forest/ai-465/$site-$rho.txt 2>&1 &
done; wait; done
same=0; diff=0; cmpdir $S/forest/ai-465-legacy $S/forest/ai-base-legacy
echo "3 p0_ai.py without --cells: identical $same, different $diff"
