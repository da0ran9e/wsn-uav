#!/bin/bash
# Chatlog 467 part 2: cell building (p0_cells.py, defaults) on the 12 near-even maps for channel seeds 1-5 again, now with the
# ch_pick column; everything else must equal the part-1 runs (c467-s<seed>). Usage: bash cells.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/s/300327426531/scratchpad
for seed in 1 2 3 4 5; do
  out=$S/forest/c467ch-s$seed; rm -rf $out
  for rho in 816 400 200 100; do
    for site in kego algonquin bausau; do
      python3 paper/j1/analysis/p0_cells.py $S/forest/pl-$site-$rho-disc $out --seed $seed > /dev/null 2> $out-$site-$rho.err &
    done
    wait
  done
done
python3 - <<'PY'
import csv, glob, os
S = "/tmp/claude-0/s/300327426531/scratchpad/forest"
bad = 0
for seed in range(1, 6):
    for f in sorted(glob.glob(f"{S}/c467ch-s{seed}/*-cells.csv")):
        m = os.path.basename(f)[:-10]
        new = [{k: v for k, v in r.items() if k != "ch_pick"} for r in csv.DictReader(open(f))]
        old = list(csv.DictReader(open(f"{S}/c467-s{seed}/{m}-cells.csv")))
        same = new == old and all(open(f"{S}/c467ch-s{seed}/{m}-{x}.csv").read() == open(f"{S}/c467-s{seed}/{m}-{x}.csv").read()
                                  for x in ("cgw", "routes", "nodes"))
        bad += not same
        if not same:
            print("differs:", seed, m)
print(f"{5 * 12 - bad} of 60 runs equal part 1 apart from ch_pick")
PY
cat $S/forest/c467ch-*.err | head -5
