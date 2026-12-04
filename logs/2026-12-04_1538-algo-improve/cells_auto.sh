#!/bin/bash
# p0_cells.py on the 12 near-even maps with the prior fitted to the shadowing spread of each link (--prior auto, chatlog 463).
# Usage: bash cells_auto.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad
for site in kego algonquin bausau; do for rho in 816 400 200 100; do
  python3 paper/j1/analysis/p0_cells.py $S/forest/pl-$site-$rho-disc $S/forest/cells-priorauto --prior auto --seed 1 > /dev/null
done; done
for f in $S/forest/cells-priorauto/*-cells.json; do cp $f logs/2026-12-04_1538-algo-improve/cells/priorauto-$(basename $f); done
ls logs/2026-12-04_1538-algo-improve/cells | wc -l
