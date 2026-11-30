#!/bin/bash
# Try ns-3.49 (latest release): build the three binaries from the same sources without the lr-wpan patch, to see whether
# the rx-cancel bug is fixed upstream and whether our modules build on the new release.
set -e
cd /home/user
if [ ! -d ns3-349 ]; then
  curl -sSL https://gitlab.com/nsnam/ns-3-dev/-/archive/ns-3.49/ns-3-dev-ns-3.49.tar.gz -o ns349.tgz
  tar xzf ns349.tgz && mv ns-3-dev-ns-3.49 ns3-349 && rm ns349.tgz
  for m in uav-sar uav-coop uav-coop2; do ln -s /home/user/wsn-uav/$m /home/user/ns3-349/src/$m; done
fi
cd ns3-349
python3 ./ns3 configure -d optimized --enable-examples --disable-tests --enable-modules="uav-sar;uav-coop;uav-coop2" 2>&1 | tail -3
cmake --build cmake-cache -j 4 --target uav-coop-deploy uav-coop-pass uav-coop2-river 2>&1 | grep -E "error|Error|warning: unused|Linking CXX executable" | head -40
ls build/src/uav-coop/examples/ build/src/uav-coop2/examples/ 2>/dev/null
