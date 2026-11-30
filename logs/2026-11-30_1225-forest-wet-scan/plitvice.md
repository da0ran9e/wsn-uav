# plitvice

- Bắt đầu: 2026-11-30 12:40:28, chạy 8 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/osm_park.py plitvice 44.8523 15.5903 /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/cache-plitvice paper/j1/maps-forest/plitvice paper/j1/figures --rel=10047860 --find 30
```

**Kết quả**

```text
step 0: no window of 400 qualifies; the centre stays
plitvice: AOI 100.0 km² of the 10 x 10 km window (Nacionalni park Plitvička jezera)
15 tiles, 30600 nodes, 1437 ways, 68 relations
{"name": "plitvice", "boundary": "Nacionalni park Plitvička jezera", "lat": 44.8523, "lon": 15.5903, "window_km": 10.0, "aoi_km2": 100.0, "trail_km": 77.8, "road_km": 76.9, "stream_km": 86.3, "trail_km_per_km2": 0.78, "forest_share_osm": 0.715, "water_share": 0.018, "buildings": 390, "peaks": 57, "huts_shelters": 6, "elev_min": 510, "elev_median": 787, "elev_max": 1269, "slope_median_deg": 10.1, "slope_gt20_share": 0.103, "slope_gt30_share": 0.01, "cells": 3853, "cells_corridor_share": 0.225, "cells_forest_share": 0.715, "cells_water_share": 0.018, "cells_steep_share": 0.009, "cell_relief_median_m": 44, "cell_relief_p90_m": 81, "R_m": 100.0, "marsh_share_osm": 0.0, "swamp_forest_share_osm": 0.001, "wc_tree_share": 0.942, "wc_open_share": 0.039, "wc_crop_share": 0.001, "wc_built_share": 0.002, "wc_water_share": 0.017, "wc_wet_share": 0.0, "land_tree_share_wc": 0.955, "cells_open_share_wc": 0.035, "cells_hole_share": 0.019, "cells_hole_share_wc": 0.016, "cells_hole_share_osm": 0.018, "land_cells": 3779, "land_convexity": 0.981, "hole_components": 5, "holes_interior": 5, "holes_interior_ge3": 3, "land_lcc_share": 1.0, "shore_pairs_per_land_cell": 0.055, "detour_median": 1.0, "detour_p90": 1.042, "find": {"box_km": 30.0, "start": [44.8523, 15.5903], "windows": 400, "windows_ok": 0}}
```
