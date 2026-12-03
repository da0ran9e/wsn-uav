# Build wsn-energy-bg lần 2

- Bắt đầu: 2026-12-03 11:20:56, chạy 11 s, mã thoát 0
- Thư mục: `/home/user/ns3-dev`

**Lệnh**

```bash
cmake --build cmake-cache -j $(nproc) --target wsn-energy-bg 2>&1 | grep -E 'error|warning:|Linking|Built target' | head -40
```

**Kết quả**

```text
[14/16] Linking CXX shared library /home/user/ns3-dev/build/lib/libns3.46-energy-optimized.so
[15/16] Linking CXX shared library /home/user/ns3-dev/build/lib/libns3.46-wsn-energy-optimized.so
[16/16] Linking CXX executable /home/user/ns3-dev/build/src/wsn-energy/examples/ns3.46-wsn-energy-bg-optimized
```
