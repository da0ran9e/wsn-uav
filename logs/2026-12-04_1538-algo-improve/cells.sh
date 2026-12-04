#!/bin/bash
# p0_cells.py on the 12 near-even maps after the lift (chatlog 463), with the channel prior worth 0, 4 and 8 beacons; flooding
# by neighbour coverage (both counts are reported). Usage: bash cells.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad
for pr in 0 4 8; do
  for site in kego algonquin bausau; do for rho in 816 400 200 100; do
    python3 paper/j1/analysis/p0_cells.py $S/forest/pl-$site-$rho-disc $S/forest/cells-prior$pr --prior $pr --seed 1 > /dev/null
  done; done
done
mkdir -p logs/2026-12-04_1538-algo-improve/cells
for pr in 0 4 8; do for f in $S/forest/cells-prior$pr/*-cells.json; do
  cp $f logs/2026-12-04_1538-algo-improve/cells/prior$pr-$(basename $f); done; done
ls logs/2026-12-04_1538-algo-improve/cells | wc -l
