#!/bin/bash
# p0_ai.py --cells (chatlog 464) on the 12 near-even maps: graph of the CGW pairs that exist, ETX of the routing tables of
# p0_cells.py --prior auto, H = 3, 4, 5, 6, 8, 10; three maps at a time. Usage: bash ai.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad
rm -rf $S/forest/ai464 && mkdir -p $S/forest/ai464
for rho in 816 400 200 100; do
  for site in kego algonquin bausau; do
    python3 paper/j1/analysis/p0_ai.py $S/forest/pl-$site-$rho-disc $S/forest/ai464 --cells $S/forest/cells-priorauto \
      > $S/forest/ai464/$site-$rho.txt 2>&1 &
  done
  wait
done
for rho in 816 400 200 100; do for site in kego algonquin bausau; do echo "== $site $rho"; cat $S/forest/ai464/$site-$rho.txt; done; done
