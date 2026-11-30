# hossa

- Bắt đầu: 2026-11-30 12:40:16, chạy 5 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/osm_park.py hossa 65.489 29.356 /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/cache-hossa paper/j1/maps-forest/hossa paper/j1/figures --rel=10507178 --find 30
```

**Kết quả**

```text
step 0: 2 of 400 windows qualify; centre 65.47975, 29.33771
hossa: AOI 80.7 km² of the 10 x 10 km window (Hossan kansallispuisto)
24 tiles, 27080 nodes, 922 ways, 69 relations
{"name": "hossa", "boundary": "Hossan kansallispuisto", "lat": 65.47975, "lon": 29.33771, "window_km": 10.0, "aoi_km2": 80.7, "trail_km": 134.9, "road_km": 19.2, "stream_km": 29.7, "trail_km_per_km2": 1.67, "forest_share_osm": 0.015, "water_share": 0.146, "buildings": 63, "peaks": 2, "huts_shelters": 1, "elev_min": 211, "elev_median": 256, "elev_max": 317, "slope_median_deg": 1.7, "slope_gt20_share": 0.003, "slope_gt30_share": 0.0, "cells": 3109, "cells_corridor_share": 0.311, "cells_forest_share": 0.014, "cells_water_share": 0.145, "cells_steep_share": 0.0, "cell_relief_median_m": 8, "cell_relief_p90_m": 19, "R_m": 100.0, "marsh_share_osm": 0.106, "swamp_forest_share_osm": 0.0, "wc_tree_share": 0.8, "wc_open_share": 0.051, "wc_crop_share": 0.0, "wc_built_share": 0.0, "wc_water_share": 0.126, "wc_wet_share": 0.023, "land_tree_share_wc": 0.932, "cells_open_share_wc": 0.018, "cells_hole_share": 0.19, "cells_hole_share_wc": 0.133, "cells_hole_share_osm": 0.183, "land_cells": 2518, "land_convexity": 0.73, "hole_components": 87, "holes_interior": 62, "holes_interior_ge3": 24, "land_lcc_share": 0.993, "shore_pairs_per_land_cell": 0.623, "detour_median": 1.022, "detour_p90": 1.286, "find": {"box_km": 30.0, "start": [65.489, 29.356], "windows": 400, "windows_ok": 2, "lat": 65.47975, "lon": 29.33771, "inside": 0.805, "hole_share": 0.144, "tree_share_land": 0.922, "shore_km_per_km2": 2.31}}
```
