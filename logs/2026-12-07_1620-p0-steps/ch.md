# Chọn CH phân tán (p0_ch.py, mặc định) chạy lại trên cell của bước trước, Kẻ Gỗ 200/km², seed kênh 1

- Bắt đầu: 2026-12-07 16:22:31, chạy 1 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/p0_ch.py /tmp/claude-0/s/300327426531/scratchpad/steps493 pl-kego-200-disc /tmp/claude-0/s/300327426531/scratchpad/steps493
```

**Kết quả**

```text
{"map": "pl-kego-200-disc", "R": 200.0, "cells": 253, "nodes": 4971, "size_target": 20, "small": 0.5, "iters_max": 0, "candidates": 165, "clusters": 18, "size_min": 13, "size_max": 15, "size_cv": 0.06, "hops_mean": 1.632, "radius_max": 5, "unassigned": 0, "connected": true, "ch_is_cl": 13, "cost": {"seed_msgs": 1379, "seed_rounds": 6, "seeds": 23, "wave_rounds": 4, "wave_msgs": 1276, "gather_msgs": 231, "advert_msgs": 870, "dissolve_rounds": 1, "dissolved": 5, "dissolve_msgs": 189, "balance_rounds": 3, "balance_msgs": 326, "moves": 10, "moved_cells": 17, "centre_msgs": 16}, "msgs_per_cell": 16.9, "frames_per_cell_hop": 4.31, "frames_per_node": 3.72}
```
