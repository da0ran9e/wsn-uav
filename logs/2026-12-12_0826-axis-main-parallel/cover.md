# Cell cách lượt bay gần nhất bao xa thì còn trong số chặng cho phép (khoảng lệch tối đa), ba bản đồ, bản không uốn

- Bắt đầu: 2026-12-12 08:35:15, chạy 9 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-12_0826-axis-main-parallel/cover.py pl-kego-200-disc,pl-bausau-816-disc,pl-algonquin-816-disc --bend 0
```

**Kết quả**

```text
pl-kego-200-disc spacing 346 offmax 3 cells 253
  dist 0.0-0.5 sp: n   60 beyond  0.00 hops mean 0.00 max 0
  dist 0.5-1.0 sp: n   56 beyond  0.00 hops mean 0.88 max 1
  dist 1.0-1.5 sp: n   58 beyond  0.00 hops mean 1.05 max 2
  dist 1.5-2.0 sp: n   35 beyond  0.00 hops mean 1.97 max 2
  dist 2.0-2.5 sp: n   28 beyond  0.00 hops mean 2.18 max 3
  dist 2.5-3.0 sp: n   13 beyond  0.00 hops mean 3.00 max 3
  dist 3.0-3.5 sp: n    3 beyond  0.00 hops mean 3.00 max 3
pl-bausau-816-disc spacing 182 offmax 4 cells 886
  dist 0.0-0.5 sp: n  166 beyond  0.00 hops mean 0.00 max 0
  dist 0.5-1.0 sp: n  181 beyond  0.00 hops mean 0.94 max 1
  dist 1.0-1.5 sp: n  164 beyond  0.00 hops mean 1.05 max 2
  dist 1.5-2.0 sp: n  172 beyond  0.00 hops mean 1.98 max 2
  dist 2.0-2.5 sp: n  103 beyond  0.00 hops mean 2.14 max 3
  dist 2.5-3.0 sp: n   56 beyond  0.00 hops mean 2.98 max 3
  dist 3.0-3.5 sp: n   24 beyond  0.00 hops mean 3.17 max 4
  dist 3.5-4.0 sp: n   15 beyond  0.00 hops mean 4.00 max 4
  dist 4.0-4.5 sp: n    3 beyond  0.67 hops mean 4.67 max 5
  dist 4.5-5.0 sp: n    2 beyond  1.00 hops mean 5.00 max 5
pl-algonquin-816-disc spacing 182 offmax 4 cells 904
  dist 0.0-0.5 sp: n  146 beyond  0.00 hops mean 0.00 max 0
  dist 0.5-1.0 sp: n  158 beyond  0.00 hops mean 0.90 max 1
  dist 1.0-1.5 sp: n  162 beyond  0.00 hops mean 1.09 max 2
  dist 1.5-2.0 sp: n  158 beyond  0.00 hops mean 1.97 max 2
  dist 2.0-2.5 sp: n  112 beyond  0.00 hops mean 2.19 max 3
  dist 2.5-3.0 sp: n   83 beyond  0.00 hops mean 2.99 max 3
  dist 3.0-3.5 sp: n   47 beyond  0.00 hops mean 3.32 max 4
  dist 3.5-4.0 sp: n   28 beyond  0.07 hops mean 4.07 max 5
  dist 4.0-4.5 sp: n    7 beyond  0.71 hops mean 4.71 max 5
  dist 4.5-5.0 sp: n    3 beyond  1.00 hops mean 5.33 max 6
```
