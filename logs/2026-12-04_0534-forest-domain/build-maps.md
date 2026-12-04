# Dựng ba bản đồ trên miền theo lưu vực con

- Bắt đầu: 2026-12-04 05:44:52, chạy 6 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
bash logs/2026-12-04_0534-forest-domain/build-maps.sh
```

**Kết quả**

```text
forest map kego-w20: R 105 m, terrain domain (land / hull 0.779) at -2739,-2499 m, 901 land cells (+135 lake), 1 land cells left out in 1 pieces, 20558 nodes, 13 clusters (cap 72) [72, 72, 72, 72, 71, 72, 72, 72, 72, 69, 52, 72, 61], BS -2228,-6512, detour p90 1.15
{"site": "kego-w20", "R": 105.0, "box_km": null, "centre_m": [-2739, -2499], "land_cells": 901, "lake_cells": 135, "cap_cells": 72, "spacing": 35.0, "seed": 1, "lake_share": 0.13, "detour_median": 1.0, "detour_p90": 1.148, "left_out_pieces": 1, "left_out_cells": 1, "domain": {"seed": 222, "units": 23, "land_km2": 25.831, "shore_km": 47.55, "clear_km": 47.25, "clear_share": 0.994, "ponds": 3, "convexity": 0.776, "candidates": 178, "prefer": "lakes", "big_km2": 0.25, "area_km2": 25.0, "stream_km2": 0.5, "convexity_cells": 0.779}}
forest map algonquin-w20: R 105 m, terrain domain (land / hull 0.614) at -1099,4584 m, 957 land cells (+402 lake), 2 land cells left out in 1 pieces, 21454 nodes, 14 clusters (cap 72) [72, 72, 72, 69, 55, 72, 49, 72, 72, 72, 72, 72, 72, 64], BS -1091,260, detour p90 1.33
{"site": "algonquin-w20", "R": 105.0, "box_km": null, "centre_m": [-1099, 4584], "land_cells": 957, "lake_cells": 402, "cap_cells": 72, "spacing": 35.0, "seed": 1, "lake_share": 0.296, "detour_median": 1.032, "detour_p90": 1.333, "left_out_pieces": 1, "left_out_cells": 2, "domain": {"seed": 135, "units": 12, "land_km2": 27.387, "shore_km": 78.775, "clear_km": 64.425, "clear_share": 0.818, "ponds": 26, "convexity": 0.619, "candidates": 103, "prefer": "lakes", "big_km2": 0.25, "area_km2": 25.0, "stream_km2": 0.5, "convexity_cells": 0.614}}
forest map bausau: R 105 m, terrain domain (land / hull 0.801) at 1834,-1217 m, 886 land cells (+6 lake), 0 land cells left out in 0 pieces, 20711 nodes, 13 clusters (cap 72) [72, 72, 72, 72, 72, 71, 71, 72, 65, 72, 56, 70, 49], BS 1682,-5410, detour p90 1.00
{"site": "bausau", "R": 105.0, "box_km": null, "centre_m": [1834, -1217], "land_cells": 886, "lake_cells": 6, "cap_cells": 72, "spacing": 35.0, "seed": 1, "lake_share": 0.007, "detour_median": 1.0, "detour_p90": 1.0, "left_out_pieces": 0, "left_out_cells": 0, "domain": {"seed": 43, "units": 29, "land_km2": 25.347, "shore_km": 1.0, "clear_km": 1.0, "clear_share": 1.0, "ponds": 0, "convexity": 0.789, "candidates": 72, "prefer": "none", "big_km2": 0.25, "area_km2": 25.0, "stream_km2": 0.5, "convexity_cells": 0.801}}
```
