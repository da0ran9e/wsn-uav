#!/bin/bash
# S0 regression: compare a mission folder built from scratch with the new binaries (NEW) against one built with CAMP-BIN5
# (OLD): every geometry, plan, pass and River output must be byte-identical, River's runs.csv except its wall-clock column.
NEW=$1; OLD=$2
ok=0; bad=0
for f in map.json clusters.csv domain-cells.csv domain-cl.csv tour.json plan-opts.json \
         $(cd $OLD && ls c*-cells.csv c*-nodesin.csv c*-nodes-s35.csv c*-routes-s35.csv c*-gateways-s35.csv c*-path-s35.csv \
           c*-bearing.json c*-speed.json plan*.txt pass*-bits-r1.bin pass*-runs.csv pass*-nodes.csv r*-rf-crit.csv); do
  if cmp -s "$NEW/$f" "$OLD/$f"; then ok=$((ok+1)); else bad=$((bad+1)); echo "DIFF $f"; fi
done
for f in $(cd $OLD && ls r*-rf-runs.csv); do
  col=$(head -1 "$OLD/$f" | tr ',' '\n' | grep -n -x wallS | cut -d: -f1)
  if cmp -s <(cut -d, -f$col --complement "$NEW/$f") <(cut -d, -f$col --complement "$OLD/$f"); then ok=$((ok+1)); else bad=$((bad+1)); echo "DIFF $f (ngoài cột wallS)"; fi
done
echo "giống từng byte: $ok tệp; khác: $bad tệp"
