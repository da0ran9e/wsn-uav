#!/bin/bash
# Old modes of forest_map.py after --place/--strong and partition(cand) (chatlog 459-460): the box maps of phase 0 and the three
# terrain-bounded maps must rebuild byte for byte (files forest_map.py writes). Usage: bash regress.sh
cd /home/user/wsn-uav/uav-l2/tools
export SIGDROP_R=105
S=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad
for a in "kego 6" "algonquin 6" "bausau 5.3"; do set -- $a
  W=$S/forest/regress-$1; rm -rf $W
  python3 forest_map.py ../../paper/j1/maps-forest/$1 $W --box $2 --seed 1 > /dev/null
  same=0; diff=0
  for f in $(cd $W && ls); do if cmp -s $W/$f $S/forest/p0b-$1/$f; then same=$((same+1)); else diff=$((diff+1)); echo "differs: $f"; fi; done
  echo "box $1: identical $same, different $diff"
done
for a in "kego kego-w20" "algonquin algonquin-w20" "bausau bausau"; do set -- $a
  W=$S/forest/regress-dom-$1; rm -rf $W
  python3 forest_map.py ../../paper/j1/maps-forest/$2 $W --domain --seed 1 > /dev/null
  same=0; diff=0
  for f in $(cd $W && ls); do if cmp -s $W/$f $S/forest/dom-$1/$f; then same=$((same+1)); else diff=$((diff+1)); echo "differs: $f"; fi; done
  echo "domain $1: identical $same, different $diff"
done
