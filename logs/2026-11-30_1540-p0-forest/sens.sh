#!/bin/bash
# Coverage of the AI-cell candidates on the three forest maps versus the hop limit H and the sky-share threshold (chatlog 448).
cd /home/user/wsn-uav
for h in 5 8 10; do for s in 0.25 0.1; do
  echo "== hmax $h, sun $s"
  python3 paper/j1/analysis/p0_mech.py aiwork /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/p0-kego /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/p0-algonquin /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/p0-bausau --hmax $h --sun $s | tail -3
done; done
