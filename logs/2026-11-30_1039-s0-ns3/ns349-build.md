# ns349-build

- Bắt đầu: 2026-11-30 12:02:14, chạy 26 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
bash logs/2026-11-30_1039-s0-ns3/ns349.sh
```

**Kết quả**

```text
Finished executing the following commands:
mkdir cmake-cache
/usr/bin/cmake -S /home/user/ns3-349 -B /home/user/ns3-349/cmake-cache -DCMAKE_BUILD_TYPE=release -DNS3_ASSERT=OFF -DNS3_LOG=OFF -DNS3_WARNINGS_AS_ERRORS=OFF -DNS3_NATIVE_OPTIMIZATIONS=ON -DNS3_EXAMPLES=ON -DNS3_TESTS=OFF -DNS3_ENABLED_MODULES=uav-sar;uav-coop;uav-coop2 -G Ninja --warn-uninitialized
/home/user/ns3-349/src/uav-coop/examples/coop-pass.cc:308:18: error: no matching function for call to ‘ns3::Callback<void, unsigned int, ns3::Ptr<ns3::Packet>, unsigned char, signed char>::Callback(main(int, char**)::<lambda(uint32_t, ns3::Ptr<ns3::Packet>, uint8_t)>)’
/home/user/ns3-349/src/core/model/callback.h:486:39: error: no type named ‘type’ in ‘struct std::enable_if<false, int>’
build/src/uav-coop/examples/:

build/src/uav-coop2/examples/:
```
