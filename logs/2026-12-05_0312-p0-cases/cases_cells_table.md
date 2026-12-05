# Bảng các trường hợp dựng cell: seed kênh 1-5, không và có mất khung

- Bắt đầu: 2026-12-05 03:47:43, chạy 0 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-05_0312-p0-cases/cases_cells.py logs/2026-12-05_0312-p0-cases/cells
```

**Kết quả**

```text
rho  loss runs | split_cells unreached(CL,CGW) | pairs_noCGW graph_pieces no_cluster | sizes_ok clusters_connected rounds | frames/node | CL_true_ratio_med CL_strong | CL_cut_vertex_cells CGW_backup_share | links_lost% nodes_missing_adv cells_CL_differs CGW_misses
816  no    15 |   0 0,0 | 0 1 0 | 15/15 True 4-10 | 19-20.2 | 1.0408-1.0468 0.38-0.414 | 0 1.000
816  yes   15 |   0 0,0 | 0 1 0 | 15/15 True 4-10 | 32.6-34 | 1.0447-1.0503 0.279-0.311 | 0 1.000 | 28.8-29.9 0 0 0
400  no    15 |   0 0,0 | 0 1 0 | 15/15 True 5-6 | 22.2-23.4 | 1.0428-1.0537 0.216-0.28 | 0 0.999
400  yes   15 |   0 0,0 | 0 1 0 | 15/15 True 5-6 | 26.6-27.4 | 1.0379-1.048 0.198-0.257 | 0 0.999 | 22.8-23.2 0 0 0
200  no    15 |   0 0,0 | 0-4 1 0 | 15/15 True 5-6 | 26.9-28.2 | 1.0522-1.0674 0.182-0.26 | 0 0.987
200  yes   15 |   0 0,0 | 0-6 1 0 | 15/15 True 5-6 | 23.2-24.1 | 1.0454-1.0639 0.178-0.252 | 0 0.987 | 19.9-21 0 0 0
100  no    15 |   0 0,0 | 0-13 1 0 | 15/15 True 3-5 | 30.2-31.9 | 1.0767-1.093 0.24-0.312 | 0 0.974
100  yes   15 |   0 0,0 | 0-14 1 0 | 15/15 True 3-5 | 25.1-26.3 | 1.0623-1.0804 0.234-0.312 | 1 0.977 | 22.7-23.4 0 0 0
```
