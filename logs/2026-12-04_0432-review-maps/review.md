# Soát ba bản đồ rừng: kiểm và hình (chạy lại sau khi đổi màu hồ)

- Bắt đầu: 2026-12-04 04:36:52, chạy 14 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
SIGDROP_R=105 python3 paper/j1/analysis/review_maps_1204.py /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest logs/2026-12-04_0432-review-maps/results
```

**Kết quả**

```text
{"site": "kego", "land_cells": 919, "devices": 20587, "on_hole": 0, "cover": {"cây": 0.9255, "cỏ": 0.0637, "cây trồng": 0.008, "đất trống": 0.0028}, "per_cell": {"min": 8, "p5": 13.0, "median": 23.0, "max": 39, "under10": 9}, "shore_cells": 87, "clusters": 13, "cluster_cells": [62, 66, 71, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72], "clusters_connected": true, "bs_km": {"min": 1.0, "max": 7.42}, "detour_p90_box": 2.435, "detour_p90_window": 2.255, "box_detour_p90": {"chosen": 2.435, "max_same_rule": 2.652, "max_any": 2.652}}
{"site": "algonquin", "land_cells": 907, "devices": 20420, "on_hole": 0, "cover": {"cây": 0.9984, "cỏ": 0.0016}, "per_cell": {"min": 6, "p5": 14.0, "median": 22.0, "max": 42, "under10": 5}, "shore_cells": 73, "clusters": 13, "cluster_cells": [53, 65, 69, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72], "clusters_connected": true, "bs_km": {"min": 1.0, "max": 7.4}, "detour_p90_box": 1.1, "detour_p90_window": 1.4, "box_detour_p90": {"chosen": 1.1, "max_same_rule": 1.206, "max_any": 2.931}}
{"site": "bausau", "land_cells": 913, "devices": 21211, "on_hole": 0, "cover": {"cây": 0.8489, "cỏ": 0.1377, "cây trồng": 0.0134}, "per_cell": {"min": 9, "p5": 15.0, "median": 23.0, "max": 38, "under10": 2}, "shore_cells": 16, "clusters": 13, "cluster_cells": [63, 67, 68, 69, 71, 71, 72, 72, 72, 72, 72, 72, 72], "clusters_connected": true, "bs_km": {"min": 1.0, "max": 6.57}, "detour_p90_box": 1.091, "detour_p90_window": 1.0, "box_detour_p90": {"chosen": 1.091, "max_same_rule": null, "max_any": 1.091}}
figures ok
```
