#!/bin/bash
# Survey of forest protected areas with lakes and wetlands (chatlog item 445): one runlog step per site, window found by --find 30.
# Usage: bash logs/2026-11-30_1225-forest-wet-scan/run.sh [SITE ...]   (from the repo root; no SITE: every site)
D=logs/2026-11-30_1225-forest-wet-scan
SP=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet
while read -r name lat lon b; do
  [ -z "$name" ] && continue
  [ $# -gt 0 ] && [[ ! " $* " == *" $name "* ]] && continue
  python3 tools/runlog.py $D/$name.md "python3 paper/j1/analysis/osm_park.py $name $lat $lon $SP/cache-$name paper/j1/maps-forest/$name paper/j1/figures $b --find 30" > /dev/null 2>&1
  echo "$name $(grep -o 'step 0: [^"]*' $D/$name.md | head -1)"
done <<'SITES'
bausau 11.4589 107.3454 --rel=7090891
dongnai 11.294 107.0394 --rel=4424412
uminhthuong 9.602 105.093 --rel=7138178
babe 22.4158 105.6079 --rel=7110785
kego 18.1134 105.964 --rel=17361701
chitwan 27.517 84.438 --rel=6083166
kaziranga 26.658 93.393 --rel=9483703
tanjungputing -3.064 112.019 --way=43990455
bialowieza 52.762 23.867 --rel=252148
hossa 65.489 29.356 --rel=10507178
muritz 53.4028 12.9209 --rel=2243493
plitvice 44.8523 15.5903 --rel=10047860
algonquin 45.657 -78.500 --rel=910784
quetico 48.3674 -91.4666 --rel=14520069
okefenokee 30.806 -82.289 --rel=4263157
SITES
