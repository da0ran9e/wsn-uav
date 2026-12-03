# Build wsn-energy-bg lần 1

- Bắt đầu: 2026-12-03 11:20:39, chạy 7 s, mã thoát 0
- Thư mục: `/home/user/ns3-dev`

**Lệnh**

```bash
cmake --build cmake-cache -j $(nproc) --target wsn-energy-bg 2>&1 | grep -E 'error|warning|Error|Linking|Built target' | head -60
```

**Kết quả**

```text
/home/user/ns3-dev/src/core/model/simulator.h:563:39: error: no matching function for call to ‘MakeEvent(std::function<void(unsigned int)>&, unsigned int&)’
                 from /home/user/ns3-dev/src/core/model/fatal-error.h:12,
/usr/include/c++/13/type_traits:2610:11: error: no type named ‘type’ in ‘struct std::enable_if<false, ns3::EventImpl*>’
```
