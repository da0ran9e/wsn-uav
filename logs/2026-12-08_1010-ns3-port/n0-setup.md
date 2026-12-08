# N0: dựng ns-3.46 có bản vá, wsn-energy và các module cũ

- Bắt đầu: 2026-12-08 10:10:38, chạy 216 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
bash tools/ns3-setup.sh
```

**Kết quả**

```text
patching file src/lr-wpan/model/lr-wpan-phy.cc
Finished executing the following commands:
mkdir cmake-cache
/usr/bin/cmake -S /home/user/ns3-dev -B /home/user/ns3-dev/cmake-cache -DCMAKE_BUILD_TYPE=release -DNS3_ASSERT=OFF -DNS3_LOG=OFF -DNS3_WARNINGS_AS_ERRORS=OFF -DNS3_NATIVE_OPTIMIZATIONS=ON -DNS3_EXAMPLES=ON -DNS3_TESTS=OFF -DNS3_ENABLED_MODULES=uav-sar;uav-coop;uav-coop2;wsn-energy -G Ninja --warn-uninitialized
[324/326] Linking CXX shared library /home/user/ns3-dev/build/lib/libns3.46-energy-optimized.so
[325/326] Linking CXX shared library /home/user/ns3-dev/build/lib/libns3.46-wsn-energy-optimized.so
[326/326] Linking CXX executable /home/user/ns3-dev/build/src/wsn-energy/examples/ns3.46-wsn-energy-bg-optimized
```
