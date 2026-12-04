#!/bin/bash
# Box mode of forest_map.py after the --domain change (chatlog 457): rebuild the three phase-0 maps and compare every file
# with forest/p0b-<site> (the maps phase 0 uses). Usage: bash regress-box.sh
cd /home/user/wsn-uav/uav-l2/tools
export SIGDROP_R=105
S=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad
for a in "kego 6" "algonquin 6" "bausau 5.3"; do set -- $a
  W=$S/forest/regress-$1; rm -rf $W
  python3 forest_map.py ../../paper/j1/maps-forest/$1 $W --box $2 --seed 1 | cut -c1-110
  same=0; diff=0
  for f in $(cd $W && ls); do if cmp -s $W/$f $S/forest/p0b-$1/$f; then same=$((same+1)); else diff=$((diff+1)); echo "differs: $f"; fi; done
  echo "$1: identical $same, different $diff"
done
