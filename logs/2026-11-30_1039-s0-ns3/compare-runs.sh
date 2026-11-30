#!/bin/bash
# River runs.csv: the new river-bin adds an 'advert' column (Trickle adverts, 0 for River); compare every other column
# except the wall-clock wallS.
NEW=$1; OLD=$2; ok=0; bad=0
for f in $(cd $OLD && ls r*-rf-runs.csv); do
  python3 - "$NEW/$f" "$OLD/$f" <<'PY' && ok=$((ok+1)) || { bad=$((bad+1)); echo "DIFF $f"; }
import csv, sys
n, o = (list(csv.DictReader(open(p))) for p in sys.argv[1:3])
keys = [k for k in o[0] if k != "wallS"]
assert all(r.get("advert", "0") == "0" for r in n), "advert not 0"
sys.exit(0 if len(n) == len(o) and all(a[k] == b[k] for a, b in zip(n, o) for k in keys) else 1)
PY
done
echo "runs.csv giống ở mọi cột chung (trừ wallS), advert = 0: $ok tệp; khác: $bad tệp"
