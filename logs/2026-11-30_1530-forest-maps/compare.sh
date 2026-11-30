#!/bin/bash
# Regression of river-bin with the G2G channel, pair-separation and probe flags left at their defaults (chatlog 447): runs.csv equal
# in every column but the wall-clock wallS; crit.csv and energy.csv equal byte for byte.
NEW=$1; OLD=$2; ok=0; bad=0
for f in $(cd $OLD && ls r*-rf-runs.csv); do
  python3 - "$NEW/$f" "$OLD/$f" <<'PY' && ok=$((ok+1)) || { bad=$((bad+1)); echo "DIFF $f"; }
import csv, sys
n, o = (list(csv.DictReader(open(p))) for p in sys.argv[1:3])
keys = [k for k in o[0] if k != "wallS"]
sys.exit(0 if len(n) == len(o) and all(a[k] == b[k] for a, b in zip(n, o) for k in keys) else 1)
PY
done
for f in $(cd $OLD && ls r*-rf-crit.csv r*-rf-energy.csv); do
  if cmp -s "$NEW/$f" "$OLD/$f"; then ok=$((ok+1)); else bad=$((bad+1)); echo "DIFF $f"; fi
done
echo "giống: $ok tệp; khác: $bad tệp"
