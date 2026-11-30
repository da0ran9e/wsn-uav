# mask-algonquin

- Bắt đầu: 2026-11-30 15:04:49, chạy 5 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/osm_park.py algonquin 45.657 -78.500 /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/cache-algonquin paper/j1/maps-forest/algonquin paper/j1/figures --rel 910784 --find 30 --mask
```

**Kết quả**

```text
step 0: 352 of 400 windows qualify; centre 45.74675, -78.62828
algonquin: AOI 100.0 km² of the 10 x 10 km window (Algonquin Provincial Park)
15 tiles, 17787 nodes, 351 ways, 19 relations
{"name": "algonquin", "boundary": "Algonquin Provincial Park", "lat": 45.74675, "lon": -78.62828, "window_km": 10.0, "aoi_km2": 100.0, "trail_km": 29.3, "road_km": 0.0, "stream_km": 32.9, "trail_km_per_km2": 0.29, "forest_share_osm": 0.697, "water_share": 0.251, "buildings": 0, "peaks": 0, "huts_shelters": 0, "elev_min": 394, "elev_median": 421, "elev_max": 557, "slope_median_deg": 2.8, "slope_gt20_share": 0.004, "slope_gt30_share": 0.0, "cells": 3853, "cells_corridor_share": 0.061, "cells_forest_share": 0.695, "cells_water_share": 0.249, "cells_steep_share": 0.001, "cell_relief_median_m": 14, "cell_relief_p90_m": 32, "R_m": 100.0, "marsh_share_osm": 0.05, "swamp_forest_share_osm": 0.0, "wc_tree_share": 0.728, "wc_open_share": 0.013, "wc_crop_share": 0.0, "wc_built_share": 0.0, "wc_water_share": 0.235, "wc_wet_share": 0.023, "land_tree_share_wc": 0.965, "cells_open_share_wc": 0.006, "cells_hole_share": 0.282, "cells_hole_share_wc": 0.253, "cells_hole_share_osm": 0.253, "land_cells": 2766, "land_convexity": 0.72, "hole_components": 38, "holes_interior": 32, "holes_interior_ge3": 9, "land_lcc_share": 0.945, "shore_pairs_per_land_cell": 0.509, "detour_median": 1.048, "detour_p90": 1.574, "find": {"box_km": 30.0, "start": [45.657, -78.5], "windows": 400, "windows_ok": 352, "lat": 45.74675, "lon": -78.62828, "inside": 1.0, "hole_share": 0.257, "tree_share_land": 0.964, "shore_km_per_km2": 2.08}}
```
