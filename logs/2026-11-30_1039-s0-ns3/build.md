# build

- Bắt đầu: 2026-11-30 10:39:12, chạy 96 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
bash logs/2026-11-30_1039-s0-ns3/setup.sh
```

**Kết quả**

```text
284c77fda5f48b43808fa218eb9ecc4c303a3a77a7b5bf89e3de5d82cef880c8  ns3.tgz
ns-3 OpenFlow Integration     : [31mOFF (missing dependency)[0m
Netmap emulation FdNetDevice  : [31mOFF (missing dependency)[0m
PyViz visualizer              : [31mOFF (Python Bindings are disabled)[0m
Python Bindings               : OFF (not requested)
SQLite support                : [32mON[0m
Eigen3 support                : [31mOFF (Eigen was not found)[0m
Tap Bridge                    : [32mON[0m
Tap FdNetDevice               : [31mOFF (missing dependency)[0m
Tests                         : OFF (not requested)


Modules configured to be built:
antenna                   buildings                 core                      
energy                    lr-wpan                   mobility                  
network                   propagation               spectrum                  
stats                     uav-coop                  uav-coop2                 
uav-sar                   


-- Configuring done (4.2s)
-- Generating done (0.1s)
-- Build files have been written to: /home/user/ns3-dev/cmake-cache
Finished executing the following commands:
mkdir cmake-cache
/usr/bin/cmake -S /home/user/ns3-dev -B /home/user/ns3-dev/cmake-cache -DCMAKE_BUILD_TYPE=release -DNS3_ASSERT=OFF -DNS3_LOG=OFF -DNS3_WARNINGS_AS_ERRORS=OFF -DNS3_NATIVE_OPTIMIZATIONS=ON -DNS3_EXAMPLES=ON -DNS3_TESTS=OFF -DNS3_ENABLED_MODULES=uav-sar;uav-coop;uav-coop2 -G Ninja --warn-uninitialized
[285/299] Building CXX object src/lr-wpan/CMakeFiles/lr-wpan.dir/model/lr-wpan-lqi-tag.cc.o
[286/299] Building CXX object src/lr-wpan/CMakeFiles/lr-wpan.dir/model/lr-wpan-interference-helper.cc.o
[287/299] Building CXX object src/lr-wpan/CMakeFiles/lr-wpan.dir/model/lr-wpan-mac-header.cc.o
[288/299] Building CXX object src/lr-wpan/CMakeFiles/lr-wpan.dir/helper/lr-wpan-helper.cc.o
[289/299] Building CXX object src/lr-wpan/CMakeFiles/lr-wpan.dir/model/lr-wpan-mac-trailer.cc.o
[290/299] Building CXX object src/lr-wpan/CMakeFiles/lr-wpan.dir/model/lr-wpan-mac-pl-headers.cc.o
[291/299] Building CXX object src/lr-wpan/CMakeFiles/lr-wpan.dir/model/lr-wpan-mac-base.cc.o
[292/299] Building CXX object src/lr-wpan/CMakeFiles/lr-wpan.dir/model/lr-wpan-spectrum-signal-parameters.cc.o
[293/299] Building CXX object src/lr-wpan/CMakeFiles/lr-wpan.dir/model/lr-wpan-spectrum-value-helper.cc.o
[294/299] Building CXX object src/lr-wpan/CMakeFiles/lr-wpan.dir/model/lr-wpan-phy.cc.o
[295/299] Building CXX object src/lr-wpan/CMakeFiles/lr-wpan.dir/model/lr-wpan-net-device.cc.o
[296/299] Building CXX object src/lr-wpan/CMakeFiles/lr-wpan.dir/model/lr-wpan-mac.cc.o
[297/299] Linking CXX shared library /home/user/ns3-dev/build/lib/libns3.46-lr-wpan-optimized.so
[298/299] Linking CXX executable /home/user/ns3-dev/build/src/uav-coop/examples/ns3.46-uav-coop-pass-optimized
[299/299] Linking CXX executable /home/user/ns3-dev/build/src/uav-coop2/examples/ns3.46-uav-coop2-river-optimized

real	1m30.403s
user	5m23.030s
sys	0m23.523s
build/src/uav-coop/examples/:
total 416
drwxr-xr-x 2 root root   4096 Nov 30 10:40 .
drwxr-xr-x 3 root root   4096 Nov 30 10:39 ..
-rwxr-xr-x 1 root root 170296 Nov 30 10:39 ns3.46-uav-coop-deploy-optimized
-rwxr-xr-x 1 root root 244368 Nov 30 10:40 ns3.46-uav-coop-pass-optimized

build/src/uav-coop2/examples/:
total 584
drwxr-xr-x 2 root root   4096 Nov 30 10:40 .
drwxr-xr-x 3 root root   4096 Nov 30 10:39 ..
-rwxr-xr-x 1 root root 587088 Nov 30 10:40 ns3.46-uav-coop2-river-optimized
```
