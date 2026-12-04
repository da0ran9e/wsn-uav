#!/bin/bash
# p0_ai.py after chatlog 464, without --cells, must write what the version before wrote (forest/ai463 of log 1558), byte for byte.
# Usage: bash same_legacy.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad
rm -rf $S/forest/ai-legacy && mkdir -p $S/forest/ai-legacy
for m in kego-816 algonquin-100 bausau-200; do
  python3 paper/j1/analysis/p0_ai.py $S/forest/pl-$m-disc $S/forest/ai-legacy > /dev/null &
done; wait
same=0; diff=0
for f in $(cd $S/forest/ai-legacy && ls); do if cmp -s $S/forest/ai-legacy/$f $S/forest/ai463/$f; then same=$((same+1)); else diff=$((diff+1)); echo "differs: $f"; fi; done
echo "identical $same, different $diff"
