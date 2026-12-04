#!/bin/bash
# Distributed cell formation (p0_cells.py) on the near-even maps of the four densities (chatlog 459-460). Usage: bash cells.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad
for site in kego algonquin bausau; do for rho in 816 400 200 100; do
  python3 paper/j1/analysis/p0_cells.py $S/forest/pl-$site-$rho-disc $S/forest/cells --hello 8 --usable 0.25 --near 0.1 --seed 1
done; done
