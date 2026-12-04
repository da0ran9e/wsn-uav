# Bảng đánh giá cho P0-DEV mục 8.7 và các phép kiểm

- Bắt đầu: 2026-12-04 15:52:26, chạy 0 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-04_1538-algo-improve/table.py logs/2026-12-04_1538-algo-improve/cells logs/2026-12-04_1523-small-fixes/ch_check.md logs/2026-12-04_1538-algo-improve/ch_check.md /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest
```

**Kết quả**

```text
| 816 | 0,28 → 0,17 | 1,03 → 1,02 | 1,04 → 1,04 | 1,07–1,12 | 36–38 → 19–20 | 67–69, 68–70, 62–69 → 68–69, 69–70, 68–69 (cap 69, 70, 69) |
| 400 | 0,38–0,39 → 0,26 | 1,05 → 1,04 | 1,04–1,05 → 1,04–1,05 | 1,12–1,20 | 30 → 22–23 | 35–39, 33–40, 35–39 → 38–39, 39–40, 38–39 (cap 39, 40, 39) |
| 200 | 0,49 → 0,37–0,38 | 1,07–1,08 → 1,05–1,06 | 1,07–1,08 → 1,06 | 1,11–1,27 | 29–30 → 27–28 | 16–20, 18–20, 17–19 → 19–20, 19–20, 18–19 (cap 20, 20, 19) |
| 100 | 0,54–0,56 → 0,48 | 1,10–1,12 → 1,09 | 1,08–1,10 → 1,08–1,09 | 1,15–1,26 | 31–33 → 30–32 | 6–9, 8–9, 5–9 → 8–9, 8–9, 8–9 (cap 9, 9, 9) |
kego 816 ch_in_cluster True True connected True covered True split 0 hops_cl 2 hops_cgw 2 unreached 0 0 was_cl 8 K 13 ch_cells_p90 1.1906 report/node 3.25
kego 400 ch_in_cluster True True connected True covered True split 0 hops_cl 2 hops_cgw 2 unreached 0 0 was_cl 6 K 13 ch_cells_p90 1.284 report/node 1.92
kego 200 ch_in_cluster True True connected True covered True split 0 hops_cl 2 hops_cgw 3 unreached 0 0 was_cl 0 K 13 ch_cells_p90 1.3756 report/node 1.17
kego 100 ch_in_cluster True True connected True covered True split 0 hops_cl 4 hops_cgw 3 unreached 0 0 was_cl 6 K 15 ch_cells_p90 1.5359 report/node 1.0
algonquin 816 ch_in_cluster True True connected True covered True split 0 hops_cl 2 hops_cgw 2 unreached 0 0 was_cl 8 K 13 ch_cells_p90 1.1729 report/node 3.25
algonquin 400 ch_in_cluster True True connected True covered True split 0 hops_cl 2 hops_cgw 2 unreached 0 0 was_cl 2 K 13 ch_cells_p90 1.2671 report/node 1.93
algonquin 200 ch_in_cluster True True connected True covered True split 0 hops_cl 2 hops_cgw 3 unreached 0 0 was_cl 3 K 13 ch_cells_p90 1.3827 report/node 1.18
algonquin 100 ch_in_cluster True True connected True covered True split 0 hops_cl 3 hops_cgw 4 unreached 0 0 was_cl 5 K 14 ch_cells_p90 1.372 report/node 1.0
bausau 816 ch_in_cluster True True connected True covered True split 0 hops_cl 2 hops_cgw 2 unreached 0 0 was_cl 4 K 13 ch_cells_p90 1.2307 report/node 3.43
bausau 400 ch_in_cluster True True connected True covered True split 0 hops_cl 2 hops_cgw 2 unreached 0 0 was_cl 5 K 13 ch_cells_p90 1.2336 report/node 1.96
bausau 200 ch_in_cluster True True connected True covered True split 0 hops_cl 2 hops_cgw 3 unreached 0 0 was_cl 5 K 13 ch_cells_p90 1.3217 report/node 1.25
bausau 100 ch_in_cluster True True connected True covered True split 0 hops_cl 3 hops_cgw 4 unreached 0 0 was_cl 5 K 14 ch_cells_p90 1.4318 report/node 1.0
```
