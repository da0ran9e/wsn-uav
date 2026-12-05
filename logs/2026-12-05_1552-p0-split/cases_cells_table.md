# Bảng các trường hợp dựng cell với mặc định mới

- Bắt đầu: 2026-12-05 16:03:25, chạy 0 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-05_1552-p0-split/cases_cells.py logs/2026-12-05_1552-p0-split/cells
```

**Kết quả**

```text
rho  loss runs | split_cells unreached(CL,CGW) | pairs_noCGW graph_pieces | frames/node report_frames/node | CL_true_ratio_med CL_strong(all, cells_with_strong) | CL_cut_vertex_cells CGW_backup_share | links_lost% nodes_missing_adv cells_CL_differs CGW_misses
816  no    15 |   0 0,0 | 0 1 | 17.3-18 1.8-1.9 | 1.0688-1.0805 0.655-0.683 | 0 0.999
816  yes   15 |   0 0,0 | 0 1 | 28.2-29.4 3.6-3.8 | 1.0784-1.0884 0.639-0.674 | 0 0.999 | 7.6-8.1 0 0 0
400  no    15 |   0 0,0 | 0 1 | 21.4-22.6 1.1-1.1 | 1.0807-1.1012 0.55-0.586 | 0 0.998
400  yes   15 |   0 0,0 | 0 1 | 24.5-25.3 2.2-2.3 | 1.0813-1.0959 0.534-0.574 | 0 0.997 | 9.7-10.3 0 0 0
200  no    15 |   0 0,0 | 0-4 1 | 26.7-28 1.0-1.0 | 1.097-1.1178 0.482-0.563 | 0 0.987
200  yes   15 |   0 0,0 | 0-6 1 | 22.8-23.5 2.0-2.0 | 1.0866-1.1094 0.439-0.567 | 0 0.984 | 16-16.5 0 0 0
100  no    15 |   0 0,0 | 0-13 1 | 30.2-31.9 1.0-1.0 | 1.1101-1.1399 0.472-0.588 | 0 0.974
100  yes   15 |   0 0,0 | 0-14 1 | 25.1-26.3 2.0-2.0 | 1.0862-1.1352 0.472-0.57 | 1 0.973 | 22.4-23.2 0 0 0
```
