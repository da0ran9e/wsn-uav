#!/bin/bash
# The three forest maps on terrain-bounded domains (chatlog 457): forest_map.py --domain, R 105 m, seed 1, figure without text.
# Usage: bash build-maps.sh
cd /home/user/wsn-uav/uav-l2/tools
export SIGDROP_R=105
S=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad
for s in kego-w20 algonquin-w20 bausau; do n=${s%-w20}
  W=$S/forest/dom-$n; rm -rf $W
  python3 forest_map.py ../../paper/j1/maps-forest/$s $W --domain --seed 1 --fig ../../paper/j1/figures/fd-$n-map.png
  python3 -c "import json; print(json.dumps(json.load(open('$W/forest.json'))))"
done
