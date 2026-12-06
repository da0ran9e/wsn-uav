#!/bin/bash
# Chatlog 473: AI node choice as it is (p0_ai.py --cells, H = 5) on the clusters and CHs of p0_ch.py (chatlog 467), 12 near-even maps,
# channel seeds 1-5; seed 1 also at H = 3 and 8. Usage: bash recheck.sh
cd /home/user/wsn-uav
S=/tmp/claude-0/s/300327426531/scratchpad/forest
for seed in 1 2 3 4 5; do
  out=$S/ai468-s$seed; rm -rf $out; mkdir -p $out
  Hs=5; [ $seed = 1 ] && Hs=3,5,8
  for m in $(for rho in 816 400 200 100; do for site in kego algonquin bausau; do echo pl-$site-$rho-disc; done; done); do
    echo "python3 paper/j1/analysis/p0_ai.py $S/$m $out --H $Hs --cells $S/c467ch-s$seed > $out/$m.out 2>&1"
  done
done | xargs -P 4 -I{} bash -c "{}"
python3 - <<'PY'
import csv, glob, collections
S = "/tmp/claude-0/s/300327426531/scratchpad/forest"
rows = []
for f in sorted(glob.glob(f"{S}/ai468-s*/p0ai-*.csv")):
    seed = f.split("ai468-s")[1].split("/")[0]
    m = f.split("p0ai-")[1][:-4]
    for r in csv.DictReader(open(f)):
        rows.append(dict(seed=int(seed), map=m, **r))
print(len(rows), "rows")
g = collections.defaultdict(list)
for r in rows:
    g[(r["variant"], int(r["H"]), m.split("-")[2] if False else r["map"].split("-")[2])].append(r)
for k in sorted(g, key=lambda k: (k[0], k[1], -int(k[2]))):
    v = g[k]
    print(k, "runs", len(v), "AI cells", sorted(int(r["ai"]) for r in v), "status", sorted({r["status"] for r in v}),
          "far max", max(int(r["far"]) for r in v), "busy rho5 max %", round(100 * max(float(r["busy_rho5"]) for r in v), 2),
          "devices into busiest max", max(int(r["devices_into_busiest"]) for r in v), "AI on CH", sum(int(r["ai_on_ch"]) for r in v))
PY
