#!/bin/bash
# Chatlog 467, cell building alone: p0_cells.py without the CH step, with --near-strong 0.1 (= --near) and --report-best 0 (all),
# must give what c466-s1 gave (seed 1, 12 maps): CGW pairs (all columns but inter), CL of every cell, routing tables of every
# cell that was not a centre cell (there 466 made the CH the CL). Same with --loss against c466L-s1. Usage: bash regress1.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/s/300327426531/scratchpad
for mode in "" "--loss"; do
  out=$S/forest/c467r${mode:+L}; rm -rf $out
  for rho in 816 400 200 100; do for site in kego algonquin bausau; do
    python3 paper/j1/analysis/p0_cells.py $S/forest/pl-$site-$rho-disc $out --seed 1 $mode > /dev/null &
  done; wait; done
done
python3 - <<'PY'
import csv, glob, json, os
S = "/tmp/claude-0/s/300327426531/scratchpad/forest"
for new, old in (("c467r", "c466-s1"), ("c467rL", "c466L-s1")):
    bad = 0
    for f in sorted(glob.glob(f"{S}/{new}/*-cgw.csv")):
        m = os.path.basename(f)[:-8]
        strip = lambda rows: [{k: v for k, v in r.items() if k != "inter"} for r in rows]
        g_new, g_old = strip(csv.DictReader(open(f))), strip(csv.DictReader(open(f"{S}/{old}/{m}-cgw.csv")))
        chc = {(r["q"], r["r"]) for r in csv.DictReader(open(f"{S}/{old}/{m}-ch.csv"))}
        c_new = {(r["q"], r["r"]): r["cl"] for r in csv.DictReader(open(f"{S}/{new}/{m}-cells.csv"))}
        c_old = {(r["q"], r["r"]): (r["cl"] if r["cl_changed_for_ch"] == "0" else None) for r in csv.DictReader(open(f"{S}/{old}/{m}-cells.csv"))}
        key = lambda l: tuple(l.split(",")[1:3])
        r_new = [l for l in open(f"{S}/{new}/{m}-routes.csv") if key(l) not in chc]
        r_old = [l for l in open(f"{S}/{old}/{m}-routes.csv") if key(l) not in chc]
        diff_cl = sum(c_old[h] is not None and c_old[h] != c_new[h] for h in c_new)
        ok = g_new == g_old and diff_cl == 0 and r_new == r_old
        bad += not ok
        if not ok:
            print(new, m, "cgw same", g_new == g_old, "CL differs", diff_cl, "routes same outside centre cells", r_new == r_old)
    print(new, "vs", old, ":", 12 - bad, "of 12 maps identical")
PY
