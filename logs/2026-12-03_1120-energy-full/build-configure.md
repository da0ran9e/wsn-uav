# Cấu hình ns-3.46 thêm module wsn-energy

- Bắt đầu: 2026-12-03 11:20:31, chạy 4 s, mã thoát 0
- Thư mục: `/home/user/ns3-dev`

**Lệnh**

```bash
python3 ./ns3 configure -d optimized --enable-examples --disable-tests --enable-modules='uav-sar;uav-coop;uav-coop2;wsn-energy' 2>&1 | tail -15
```

**Kết quả**

```text


Modules configured to be built:
antenna                   buildings                 core                      
energy                    lr-wpan                   mobility                  
network                   propagation               spectrum                  
stats                     uav-coop                  uav-coop2                 
uav-sar                   wsn-energy                


-- Configuring done (2.3s)
-- Generating done (0.3s)
-- Build files have been written to: /home/user/ns3-dev/cmake-cache
Finished executing the following commands:
/usr/bin/cmake -S /home/user/ns3-dev -B /home/user/ns3-dev/cmake-cache -DCMAKE_BUILD_TYPE=release -DNS3_ASSERT=OFF -DNS3_LOG=OFF -DNS3_WARNINGS_AS_ERRORS=OFF -DNS3_NATIVE_OPTIMIZATIONS=ON -DNS3_EXAMPLES=ON -DNS3_TESTS=OFF -DNS3_ENABLED_MODULES=uav-sar;uav-coop;uav-coop2;wsn-energy --warn-uninitialized
```
