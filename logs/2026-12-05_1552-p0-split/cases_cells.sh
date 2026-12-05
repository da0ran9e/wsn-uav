#!/bin/bash
# Chatlog 467: cell building alone (p0_cells.py, strong nodes within 0.3 for CL, reports keep 2 per adjacent cell) on the 12 near-even maps for channel seeds 1-5, without and with frame
# loss (--loss: reports twice, flood in waves with neighbour coverage over every sender heard, three repair rounds).
# Usage: bash cases_cells.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/s/300327426531/scratchpad
for seed in 1 2 3 4 5; do
  for mode in "" "--loss"; do
    out=$S/forest/c467${mode:+L}-s$seed; rm -rf $out
    for rho in 816 400 200 100; do
      for site in kego algonquin bausau; do
        python3 paper/j1/analysis/p0_cells.py $S/forest/pl-$site-$rho-disc $out --seed $seed $mode > /dev/null 2> $out-$site-$rho.err &
      done
      wait
    done
  done
done
mkdir -p logs/2026-12-05_1552-p0-split/cells
for d in $S/forest/c467*-s*; do [ -d $d ] || continue; for f in $d/*-cells.json; do cp $f logs/2026-12-05_1552-p0-split/cells/$(basename $d)-$(basename $f); done; done
ls logs/2026-12-05_1552-p0-split/cells | wc -l; cat $S/forest/c467*.err | head -5
