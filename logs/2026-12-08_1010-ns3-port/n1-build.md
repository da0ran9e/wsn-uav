# N1: build module wsn-p0

- Bắt đầu: 2026-12-08 10:30:27, chạy 10 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
cd /home/user/ns3-dev && python3 ./ns3 configure -d optimized --enable-examples --disable-tests --enable-modules='uav-sar;uav-coop;uav-coop2;wsn-energy;lorawan;wsn-p0' 2>&1 | tail -2 && cmake --build cmake-cache -j 4 --target wsn-p0 p0-cells-check p0-run 2>&1 | grep -E 'error|Error|warning|Linking' | head -40
```

**Kết quả**

```text
Finished executing the following commands:
/usr/bin/cmake -S /home/user/ns3-dev -B /home/user/ns3-dev/cmake-cache -DCMAKE_BUILD_TYPE=release -DNS3_ASSERT=OFF -DNS3_LOG=OFF -DNS3_WARNINGS_AS_ERRORS=OFF -DNS3_NATIVE_OPTIMIZATIONS=ON -DNS3_EXAMPLES=ON -DNS3_TESTS=OFF -DNS3_ENABLED_MODULES=uav-sar;uav-coop;uav-coop2;wsn-energy;lorawan;wsn-p0 --warn-uninitialized
[7/9] Linking CXX shared library /home/user/ns3-dev/build/lib/libns3.46-wsn-p0-optimized.so
[8/9] Linking CXX executable /home/user/ns3-dev/build/src/wsn-p0/examples/ns3.46-p0-cells-check-optimized
[9/9] Linking CXX executable /home/user/ns3-dev/build/src/wsn-p0/examples/ns3.46-p0-run-optimized
```
