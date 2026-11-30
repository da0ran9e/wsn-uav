#!/bin/bash
# A2: reproduce the river-bin crash of campaign 4 (lmd 4 r500 16, cluster C10, --firstRun=31600110) with the S0 binaries:
# LM-Tour plan on the seed-1 CHORD geometry, then the mission on simulation seed 4 (task.sh flags).
set -e
T=/home/user/wsn-uav/uav-l2/tools
CP=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/k9/A2/CP/r500/R1/k16-s1; LMD=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/k9/A2/LMD/r500/R4/k16-s1
mkdir -p $(dirname $LMD)
time python3 $T/lm_tour.py plan $CP --out $LMD --R 450 --xi auto --theta 1 --rounds 1 --dtspn --weight cl --wmin 1 | tail -5
time python3 $T/mission.py --clusters 16 --seed 1 --bin /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/k9/NEWBIN-S0 --windowKB 400 --windowAt crit --critRing domain --axeNear --kinPass   --mapRuns --env r500 --riverRepair 20 --schemes rf --jobs 4 --runSeed 4 --work $LMD 2>&1 | tail -25
