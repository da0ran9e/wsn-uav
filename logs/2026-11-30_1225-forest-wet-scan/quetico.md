# quetico

- Bắt đầu: 2026-11-30 12:37:56, chạy 64 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/osm_park.py quetico 48.3674 -91.4666 /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/cache-quetico paper/j1/maps-forest/quetico paper/j1/figures --rel=14520069 --find 30
```

**Kết quả**

```text
step 0: 400 of 400 windows qualify; centre 48.42115, -91.36392
quetico: AOI 100.0 km² of the 10 x 10 km window (Quetico Provincial Park)
15 tiles, 51838 nodes, 839 ways, 41 relations
{"name": "quetico", "boundary": "Quetico Provincial Park", "lat": 48.42115, "lon": -91.36392, "window_km": 10.0, "aoi_km2": 100.0, "trail_km": 4.9, "road_km": 0.0, "stream_km": 74.1, "trail_km_per_km2": 0.05, "forest_share_osm": 0.717, "water_share": 0.184, "buildings": 0, "peaks": 0, "huts_shelters": 0, "elev_min": 380, "elev_median": 416, "elev_max": 483, "slope_median_deg": 2.9, "slope_gt20_share": 0.004, "slope_gt30_share": 0.0, "cells": 3853, "cells_corridor_share": 0.017, "cells_forest_share": 0.713, "cells_water_share": 0.186, "cells_steep_share": 0.0, "cell_relief_median_m": 15, "cell_relief_p90_m": 30, "R_m": 100.0, "marsh_share_osm": 0.048, "swamp_forest_share_osm": 0.0, "wc_tree_share": 0.776, "wc_open_share": 0.006, "wc_crop_share": 0.0, "wc_built_share": 0.0, "wc_water_share": 0.218, "wc_wet_share": 0.0, "land_tree_share_wc": 0.946, "cells_open_share_wc": 0.0, "cells_hole_share": 0.239, "cells_hole_share_wc": 0.213, "cells_hole_share_osm": 0.186, "land_cells": 2933, "land_convexity": 0.762, "hole_components": 75, "holes_interior": 61, "holes_interior_ge3": 28, "land_lcc_share": 0.984, "shore_pairs_per_land_cell": 0.776, "detour_median": 1.061, "detour_p90": 1.446, "find": {"box_km": 30.0, "start": [48.3674, -91.4666], "windows": 400, "windows_ok": 400, "lat": 48.42115, "lon": -91.36392, "inside": 1.0, "hole_share": 0.218, "tree_share_land": 0.963, "shore_km_per_km2": 3.41}}
```
