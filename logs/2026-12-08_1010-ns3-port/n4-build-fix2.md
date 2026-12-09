# N3–N4: dựng lại wsn-p0 sau khi thêm phép đếm ACK nhầm (chọn CH, lưới), danh sách tin chưa tới, và bỏ ghi tệp cell rỗng khi cell lấy từ tệp

- Bắt đầu: 2026-12-08 15:28:59, chạy 10 s, mã thoát 0
- Thư mục: `/home/user/ns3-dev`

**Lệnh**

```bash
cmake --build cmake-cache -j 2 --target wsn-p0 p0-run 2>&1 | grep -E 'error|Linking|FAILED' | head -30
```

**Kết quả**

```text
[4/6] Linking CXX shared library /home/user/ns3-dev/build/lib/libns3.46-wsn-p0-optimized.so
[6/6] Linking CXX executable /home/user/ns3-dev/build/src/wsn-p0/examples/ns3.46-p0-run-optimized
```
