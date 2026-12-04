# Dựng lại ba bản đồ trên miền mới (nước hẹp không chặn, chọn theo độ vòng)

- Bắt đầu: 2026-12-04 05:49:51, chạy 5 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
bash logs/2026-12-04_0534-forest-domain/build-maps.sh
```

**Kết quả**

```text
forest map kego-w20: R 105 m, terrain domain (land / hull 0.711) at 1915,-3455 m, 895 land cells (+192 lake), 0 land cells left out in 0 pieces, 20299 nodes, 13 clusters (cap 72) [72, 59, 72, 72, 70, 69, 51, 72, 72, 72, 72, 72, 70], BS 1500,-7458, detour p90 2.04
{"site": "kego-w20", "R": 105.0, "box_km": null, "centre_m": [1915, -3455], "land_cells": 895, "lake_cells": 192, "cap_cells": 72, "spacing": 35.0, "seed": 1, "lake_share": 0.177, "detour_median": 1.077, "detour_p90": 2.036, "left_out_pieces": 0, "left_out_cells": 0, "domain": {"seed": 328, "units": 16, "land_km2": 25.619, "shore_km": 32.05, "clear_km": 31.2, "clear_share": 0.973, "ponds": 4, "detour_median": 1.0, "detour_p90": 1.612, "convexity": 0.717, "candidates": 182, "prefer": "lakes", "big_km2": 0.25, "area_km2": 25.0, "stream_km2": 0.5, "convexity_cells": 0.711}}
forest map algonquin-w20: R 105 m, terrain domain (land / hull 0.69) at -5069,5137 m, 904 land cells (+189 lake), 0 land cells left out in 0 pieces, 20375 nodes, 13 clusters (cap 72) [72, 72, 70, 72, 72, 72, 72, 69, 72, 71, 70, 51, 69], BS -5274,260, detour p90 1.42
{"site": "algonquin-w20", "R": 105.0, "box_km": null, "centre_m": [-5069, 5137], "land_cells": 904, "lake_cells": 189, "cap_cells": 72, "spacing": 35.0, "seed": 1, "lake_share": 0.173, "detour_median": 1.0, "detour_p90": 1.421, "left_out_pieces": 0, "left_out_cells": 0, "domain": {"seed": 141, "units": 15, "land_km2": 25.631, "shore_km": 35.825, "clear_km": 30.2, "clear_share": 0.843, "ponds": 12, "detour_median": 1.0, "detour_p90": 1.524, "convexity": 0.69, "candidates": 134, "prefer": "lakes", "big_km2": 0.25, "area_km2": 25.0, "stream_km2": 0.5, "convexity_cells": 0.69}}
forest map bausau: R 105 m, terrain domain (land / hull 0.801) at 1834,-1217 m, 886 land cells (+6 lake), 0 land cells left out in 0 pieces, 20711 nodes, 13 clusters (cap 72) [72, 72, 72, 72, 72, 71, 71, 72, 65, 72, 56, 70, 49], BS 1682,-5410, detour p90 1.00
{"site": "bausau", "R": 105.0, "box_km": null, "centre_m": [1834, -1217], "land_cells": 886, "lake_cells": 6, "cap_cells": 72, "spacing": 35.0, "seed": 1, "lake_share": 0.007, "detour_median": 1.0, "detour_p90": 1.0, "left_out_pieces": 0, "left_out_cells": 0, "domain": {"seed": 43, "units": 29, "land_km2": 25.347, "shore_km": 0.825, "clear_km": 0.825, "clear_share": 1.0, "ponds": 0, "detour_median": 1.0, "detour_p90": 1.0, "convexity": 0.789, "candidates": 72, "prefer": "none", "big_km2": 0.25, "area_km2": 25.0, "stream_km2": 0.5, "convexity_cells": 0.801}}
```
