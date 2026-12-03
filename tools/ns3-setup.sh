#!/bin/bash
# Build the ns-3.46 tree the mission pipeline expects at /home/user/ns3-dev (a fresh container has none), with this repo's
# patches to ns-3 (tools/ns3-patches/*.patch), then the three binaries of uav-l2/tools/mission.py.
#   bash tools/ns3-setup.sh [OUT_BIN]
# OUT_BIN (optional): copy deploy-bin, pass-bin, river-bin, energy-bg and the ns-3 libraries they load into OUT_BIN/{,lib/}
# (pass-lib/ is a link to lib/), the layout mission.py --bin takes. First written for S0 of paper/j1/SIM-PLAN-vi.md
# (2026-11-30); energy-bg (module wsn-energy, paper/j1/ENERGY-MODEL-vi.md) added 2026-12-03.
set -e
REPO=$(cd "$(dirname "$0")/.." && pwd)
NS3=/home/user/ns3-dev
if [ ! -d $NS3 ]; then
  cd /home/user
  curl -sSL https://gitlab.com/nsnam/ns-3-dev/-/archive/ns-3.46/ns-3-dev-ns-3.46.tar.gz -o ns3.tgz
  tar xzf ns3.tgz && mv ns-3-dev-ns-3.46 ns3-dev && rm ns3.tgz
  for m in uav-sar uav-coop uav-coop2; do ln -s $REPO/$m $NS3/src/$m; done
  for p in $REPO/tools/ns3-patches/*.patch; do (cd $NS3 && patch -p1 < $p); done
fi
[ -e $NS3/src/wsn-energy ] || ln -s $REPO/wsn-energy $NS3/src/wsn-energy
cd $NS3
python3 ./ns3 configure -d optimized --enable-examples --disable-tests --enable-modules="uav-sar;uav-coop;uav-coop2;wsn-energy" | tail -3
cmake --build cmake-cache -j "$(nproc)" --target uav-coop-deploy uav-coop-pass uav-coop2-river wsn-energy-bg | tail -3
if [ -n "$1" ]; then
  B=$NS3/build; mkdir -p "$1/lib"
  cp $B/src/uav-coop/examples/ns3.46-uav-coop-deploy-optimized "$1/deploy-bin"
  cp $B/src/uav-coop/examples/ns3.46-uav-coop-pass-optimized "$1/pass-bin"
  cp $B/src/uav-coop2/examples/ns3.46-uav-coop2-river-optimized "$1/river-bin"
  cp $B/src/wsn-energy/examples/ns3.46-wsn-energy-bg-optimized "$1/energy-bg"
  for b in deploy-bin pass-bin river-bin energy-bg; do LD_LIBRARY_PATH=$B/lib ldd "$1/$b" | grep -o 'libns3[^ ]*'; done | sort -u |
    while read -r l; do cp "$B/lib/$l" "$1/lib/"; done
  ln -sfn lib "$1/pass-lib"
  sha256sum "$1"/*-bin "$1"/lib/*.so | sed "s|$1/||"
fi
