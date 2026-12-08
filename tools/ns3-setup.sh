#!/bin/bash
# Build the ns-3.46 tree the mission pipeline expects at /home/user/ns3-dev (a fresh container has none), with this repo's
# patches to ns-3 (tools/ns3-patches/*.patch), then the three binaries of uav-l2/tools/mission.py.
#   bash tools/ns3-setup.sh [OUT_BIN]
# OUT_BIN (optional): copy deploy-bin, pass-bin, river-bin, energy-bg and the ns-3 libraries they load into OUT_BIN/{,lib/}
# (pass-lib/ is a link to lib/), the layout mission.py --bin takes. First written for S0 of paper/j1/SIM-PLAN-vi.md
# (2026-11-30); energy-bg (module wsn-energy, paper/j1/ENERGY-MODEL-vi.md) added 2026-12-03.
# 2026-12-08 (chatlog 497): also the external module lorawan (signetlabdei, pinned below), HiGHS (the MILP solver of
# scipy.optimize.milp, for the C++ ports of the phase-0 algorithms) and this repo's module wsn-p0 (phase 0 in ns-3).
set -e
REPO=$(cd "$(dirname "$0")/.." && pwd)
NS3=/home/user/ns3-dev
LORAWAN_TAG=v0.3.5                                       # signetlabdei/lorawan for ns-3.46(.1)
LORAWAN_COMMIT=9abb0a0ec17598dcf2682fd66faf89cd723627c4
HIGHS_TAG=v1.12.0                                        # the HiGHS of scipy 1.17.1
HIGHS=/home/user/highs
if [ ! -d $NS3 ]; then
  cd /home/user
  curl -sSL https://gitlab.com/nsnam/ns-3-dev/-/archive/ns-3.46/ns-3-dev-ns-3.46.tar.gz -o ns3.tgz
  tar xzf ns3.tgz && mv ns-3-dev-ns-3.46 ns3-dev && rm ns3.tgz
  for m in uav-sar uav-coop uav-coop2; do ln -s $REPO/$m $NS3/src/$m; done
  for p in $REPO/tools/ns3-patches/*.patch; do (cd $NS3 && patch -p1 < $p); done
fi
[ -e $NS3/src/wsn-energy ] || ln -s $REPO/wsn-energy $NS3/src/wsn-energy
[ -e $NS3/src/wsn-p0 ] || ln -s $REPO/wsn-p0 $NS3/src/wsn-p0
if [ ! -d $NS3/src/lorawan ]; then
  git clone -q --branch $LORAWAN_TAG https://github.com/signetlabdei/lorawan $NS3/src/lorawan 2> /dev/null
fi
[ "$(git -C $NS3/src/lorawan rev-parse HEAD)" = $LORAWAN_COMMIT ] || { echo "lorawan is not at $LORAWAN_COMMIT"; exit 1; }
if [ ! -f $HIGHS/lib/libhighs.so ]; then
  T=$(mktemp -d)
  git clone -q --depth 1 --branch $HIGHS_TAG https://github.com/ERGO-Code/HiGHS $T/HiGHS 2> /dev/null
  cmake -S $T/HiGHS -B $T/HiGHS/build -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=ON -DFAST_BUILD=ON \
    -DCMAKE_INSTALL_PREFIX=$HIGHS > /dev/null
  cmake --build $T/HiGHS/build -j "$(nproc)" | tail -1
  cmake --install $T/HiGHS/build > /dev/null
  rm -rf $T
fi
cd $NS3
python3 ./ns3 configure -d optimized --enable-examples --disable-tests \
  --enable-modules="uav-sar;uav-coop;uav-coop2;wsn-energy;lorawan;wsn-p0" | tail -3
cmake --build cmake-cache -j "$(nproc)" --target uav-coop-deploy uav-coop-pass uav-coop2-river wsn-energy-bg \
  p0-cells-check p0-run | tail -3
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
