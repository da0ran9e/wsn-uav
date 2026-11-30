#!/bin/bash
# S0 (paper/j1/SIM-PLAN-vi.md): rebuild the ns-3.46 tree at /home/user/ns3-dev from the tagged release and build the three
# binaries of the mission pipeline from the current wsn-uav sources (logs/2026-10-22_1732-env-setup/setup.sh, targets only).
set -e
cd /home/user
if [ ! -d ns3-dev ]; then
  curl -sSL https://gitlab.com/nsnam/ns-3-dev/-/archive/ns-3.46/ns-3-dev-ns-3.46.tar.gz -o ns3.tgz
  sha256sum ns3.tgz
  tar xzf ns3.tgz && mv ns-3-dev-ns-3.46 ns3-dev && rm ns3.tgz
  for m in uav-sar uav-coop uav-coop2; do ln -s /home/user/wsn-uav/$m /home/user/ns3-dev/src/$m; done
fi
cd ns3-dev
python3 ./ns3 configure -d optimized --enable-examples --disable-tests --enable-modules="uav-sar;uav-coop;uav-coop2" 2>&1 | tail -25
time cmake --build cmake-cache -j 4 --target uav-coop-deploy uav-coop-pass uav-coop2-river 2>&1 | tail -15
ls -la build/src/uav-coop/examples/ build/src/uav-coop2/examples/
