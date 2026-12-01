#!/bin/bash
# mission.py --phase0 after chatlog 450 (map and deploy only, no tour) on Kẻ Gỗ, then compare every file with the run of
# 2026-12-01_0738 (old --phase0, which also made the tour and River-plan inputs). Usage: bash phase0.sh
cd /home/user/wsn-uav
export SIGDROP_R=105
S=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad
W=$S/forest/p0c-kego
python3 uav-l2/tools/mission.py --forest paper/j1/maps-forest/kego --box 6 --seed 1 --bin $S/k9/NEWBIN-S1 --phase0 --work $W 2>&1 \
  | grep -E "^forest map|^tour|^bearings" | cut -c1-120
echo "files only in the new run:"; comm -13 <(cd $S/forest/p0b-kego && ls | sort) <(cd $W && ls | sort)
echo "files only in the old run:"; comm -23 <(cd $S/forest/p0b-kego && ls | sort) <(cd $W && ls | sort) | tr '\n' ' '; echo
same=0; diff=0
for f in $(cd $W && ls); do [ -f $W/$f ] || continue; if cmp -s $W/$f $S/forest/p0b-kego/$f; then same=$((same+1)); else diff=$((diff+1)); echo "differs: $f"; fi; done
echo "identical: $same, different: $diff"
