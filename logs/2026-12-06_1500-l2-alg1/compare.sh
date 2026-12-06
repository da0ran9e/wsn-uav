#!/bin/bash
# Old algorithm 1 (p0_aicells.py, defaults) against the improved trial (p0_aicells2.py: --extra 4 --kicks 8 --judge 4, budget
# 10 kJ a year at rho 5), 12 near-even maps, channel seed 1, H = 5. Both judged the same way (evalset.py / the table of k).
cd /home/user/wsn-uav
S=/tmp/claude-0/-home-user/fd83db84-4832-5a0e-be6a-d1201f4d6a60/scratchpad/forest; D=logs/2026-12-06_1500-l2-alg1
mkdir -p $S/a1-s1 $S/a2-s1
for rho in 816 400 200 100; do
  for site in kego algonquin bausau; do
    m=pl-$site-$rho-disc
    ( python3 paper/j1/analysis/p0_aicells.py $S/c-s1 $m $S/a1-s1 > /dev/null 2>&1
      python3 $D/evalset.py $S/c-s1 $m $S/a1-s1/$m-aicells.csv 2>/dev/null | grep ai= > $S/a1-s1/$m.eval
      python3 paper/j1/analysis/p0_aicells2.py $S/c-s1 $m $S/a2-s1 --extra 4 --kicks 8 --judge 4 > /dev/null 2>&1 ) &
  done
  wait
done
python3 - <<'PY'
import json
S = "/tmp/claude-0/-home-user/fd83db84-4832-5a0e-be6a-d1201f4d6a60/scratchpad/forest"
print("| Bản đồ | Cũ: AI cell, node tốn nhất kJ, mất tối đa | Mới theo số AI cell: node tốn nhất kJ (mất tối đa) | Giữ | Thời gian mới |")
print("|---|---|---|---|---|")
for rho in (816, 400, 200, 100):
    for site in ("kego", "algonquin", "bausau"):
        m = f"pl-{site}-{rho}-disc"
        old = dict(kv.split("=") for kv in open(f"{S}/a1-s1/{m}.eval").read().split()[1:])
        j = json.load(open(f"{S}/a2-s1/{m}-aicells.json"))
        row = "; ".join(f"{t['k']}: {t['peak_kJ']} ({t['lost_max']})" for t in j["table"])
        print(f"| {site} {rho} | {old['ai']}, {old['peak_kJ']}, {old['lost_max']} | {row} | {j['ai']}{'' if j['met'] else ' (chưa đạt)'} | {j['seconds']} s |")
PY
