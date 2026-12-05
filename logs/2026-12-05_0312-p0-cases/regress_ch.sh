#!/bin/bash
# After the CH choice of chatlog 466 (pieces, k at most the candidate cells, last candidate cell kept, other chains): the old
# modes of forest_map.py and the 24 maps must match the files of log 0256 byte for byte; p0_cells.py on the 12 near-even maps
# is compared with cells-465 (clusters, CH, cells, CGW, routing tables). Usage: bash regress_ch.sh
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
echo "forest_map.py: identical $same, different $diff"
rm -rf $S/forest/cells-466a
for site in kego algonquin bausau; do for rho in 816 400 200 100; do
  python3 paper/j1/analysis/p0_cells.py $S/forest/pl-$site-$rho-disc $S/forest/cells-466a --prior auto --seed 1 > /dev/null &
done; wait; done
same=0; diff=0
for f in $(cd $S/forest/cells-466a && ls *.csv); do
  if cmp -s $S/forest/cells-466a/$f $S/forest/cells-465/$f; then same=$((same+1)); else diff=$((diff+1)); echo "differs: $f"; fi
done
echo "p0_cells.py csv files: identical $same, different $diff"
