# Kiểm ba bản đồ mới như REVIEW mục 1.2, hình rv4

- Bắt đầu: 2026-12-04 05:51:28, chạy 3 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
SIGDROP_R=105 python3 paper/j1/analysis/review_domain_1204.py /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest logs/2026-12-04_0534-forest-domain
```

**Kết quả**

```text
{"site": "kego", "map_dir": "kego-w20", "land_cells": 895, "lake_cells": 192, "land_km2": 25.64, "convexity": 0.711, "detour_median": 1.077, "detour_p90": 2.036, "devices": 20299, "on_hole": 0, "cover": {"cây": 0.9417, "cỏ": 0.0502, "cây trồng": 0.0064, "đất trống": 0.0017}, "per_cell": {"min": 8, "median": 23.0, "max": 39, "under10": 4}, "shore_cells": 67, "clusters": 13, "cluster_cells": [51, 59, 69, 70, 70, 72, 72, 72, 72, 72, 72, 72, 72], "clusters_connected": true, "bs": [1500, -7458], "bs_km": {"min": 1.18, "max": 7.32}, "bs_cover": "cây", "bs_in_park": true, "box": {"land_cells": 919, "lake_cells": 304, "convexity": 0.74, "detour_median": 1.1, "detour_p90": 2.435}}
{"site": "algonquin", "map_dir": "algonquin-w20", "land_cells": 904, "lake_cells": 189, "land_km2": 25.89, "convexity": 0.69, "detour_median": 1.0, "detour_p90": 1.421, "devices": 20375, "on_hole": 0, "cover": {"cây": 0.999, "cỏ": 0.001}, "per_cell": {"min": 8, "median": 22.0, "max": 37, "under10": 5}, "shore_cells": 68, "clusters": 13, "cluster_cells": [51, 69, 69, 70, 70, 71, 72, 72, 72, 72, 72, 72, 72], "clusters_connected": true, "bs": [-5274, 260], "bs_km": {"min": 2.27, "max": 8.29}, "bs_cover": "cây", "bs_in_park": true, "box": {"land_cells": 907, "lake_cells": 342, "convexity": 0.765, "detour_median": 1.0, "detour_p90": 1.1}}
{"site": "bausau", "map_dir": "bausau", "land_cells": 886, "lake_cells": 6, "land_km2": 25.38, "convexity": 0.801, "detour_median": 1.0, "detour_p90": 1.0, "devices": 20711, "on_hole": 0, "cover": {"cây": 0.9911, "cỏ": 0.0087, "cây trồng": 0.0002}, "per_cell": {"min": 11, "median": 23.0, "max": 38, "under10": 0}, "shore_cells": 2, "clusters": 13, "cluster_cells": [49, 56, 65, 70, 71, 71, 72, 72, 72, 72, 72, 72, 72], "clusters_connected": true, "bs": [1682, -5410], "bs_km": {"min": 1.79, "max": 7.71}, "bs_cover": "ngoài cửa sổ", "bs_in_park": null, "box": {"land_cells": 913, "lake_cells": 44, "convexity": 0.93, "detour_median": 1.0, "detour_p90": 1.091}}
figures ok
```
