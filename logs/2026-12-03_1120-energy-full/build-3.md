# Build wsn-energy-bg lần 3 (thêm --chanSeed)

- Bắt đầu: 2026-12-03 11:28:58, chạy 7 s, mã thoát 0
- Thư mục: `/home/user/ns3-dev`

**Lệnh**

```bash
cmake --build cmake-cache -j $(nproc) --target wsn-energy-bg 2>&1 | grep -E 'error|warning:|Linking' | head -20
```

**Kết quả**

```text
[2/2] Linking CXX executable /home/user/ns3-dev/build/src/wsn-energy/examples/ns3.46-wsn-energy-bg-optimized
```
