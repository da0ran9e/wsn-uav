#!/bin/bash
# The new p0_cells.py with --prior 0 --flood all on the maps of chatlog 462 (before the lift): CGWs must match the earlier
# output byte for byte, CLs and routes must match in every cell that holds no CH. Usage: bash same_p0.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad
for site in kego algonquin bausau; do for rho in 816 400 200 100; do
  python3 paper/j1/analysis/p0_cells.py $S/forest/pl-$site-$rho-disc $S/forest/cells-same --prior 0 --flood all --seed 1 > /dev/null
done; done
python3 - <<'PY'
import csv, glob, os, filecmp
S = "/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest"
for f in sorted(glob.glob(f"{S}/cells-same/*-ch.csv")):
    m = os.path.basename(f)[:-7]
    chc = {(r["q"], r["r"]) for r in csv.DictReader(open(f))}
    cgw = filecmp.cmp(f"{S}/cells-same/{m}-cgw.csv", f"{S}/cells/{m}-cgw.csv", shallow=False)
    old = {(r["q"], r["r"]): r["cl"] for r in csv.DictReader(open(f"{S}/cells/{m}-cells.csv"))}
    new = {(r["q"], r["r"]): r["cl"] for r in csv.DictReader(open(f"{S}/cells-same/{m}-cells.csv"))}
    cl_diff = sum(old[h] != new[h] for h in old if h not in chc)
    ro = [l for l in open(f"{S}/cells/{m}-routes.csv")]
    rn = [l for l in open(f"{S}/cells-same/{m}-routes.csv")]
    key = lambda l: tuple(l.split(",")[1:3])
    rdiff = sum(a != b for a, b in zip(ro, rn) if key(a) not in chc) + abs(len(ro) - len(rn))
    changed = sum(old[h] != new[h] for h in chc)
    print(f"{m:22s} cgw_identical {cgw} cl_diff_non_ch {cl_diff} route_rows_diff_non_ch {rdiff} ch_cells {len(chc)} cl_changed_in_ch_cells {changed}")
PY
