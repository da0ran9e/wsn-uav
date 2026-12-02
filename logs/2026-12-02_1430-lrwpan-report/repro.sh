#!/bin/bash
# Minimal reproduction of the lr-wpan rx-cancel bug on ns-3.49 (/home/user/ns3-349), with and without
# tools/ns3-patches/lr-wpan-phy-rx-cancel.patch. The program is compiled outside the tree against its headers and libraries
# (the tree's scratch/ would also build this repo's uav-sar module, which does not compile on 3.49). The tree carries the patch;
# it is reversed and only the lr-wpan library rebuilt for the second run, then applied and rebuilt again, so the tree is left
# as found.
set -u
REPO=/home/user/wsn-uav
NS3=/home/user/ns3-349
P=$REPO/tools/ns3-patches/lr-wpan-phy-rx-cancel.patch
B=$NS3/build
OUT=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/lrwpan-repro
mkdir -p $OUT
cd $NS3 && cmake cmake-cache > /dev/null   # forget the scratch target of a first attempt
LIBS=$(ls $B/lib/libns3.49-*-optimized.so | grep -v uav | sed 's|.*/lib\(ns3[^ ]*\)\.so|-l\1|' | tr '\n' ' ')
g++ -std=c++20 -O2 -DNS3_BUILD_PROFILE_OPTIMIZED -I$B/include $REPO/tools/ns3-patches/lr-wpan-rx-cancel-repro.cc -L$B/lib $LIBS \
  -o $OUT/repro && echo "compiled"
run() { LD_LIBRARY_PATH=$B/lib $OUT/repro; echo "exit $?"; }
echo "== ns-3.49 with the patch"
run
echo "== ns-3.49 without the patch (release code)"
patch -R -p1 < $P > /dev/null && cmake --build cmake-cache --target lr-wpan 2>&1 | tail -1
run
echo "== patch applied again"
patch -p1 < $P > /dev/null && cmake --build cmake-cache --target lr-wpan 2>&1 | tail -1
patch --dry-run -R -p1 < $P > /dev/null && echo "tree patched again"
run
