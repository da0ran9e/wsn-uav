# bialowieza

- Bắt đầu: 2026-11-30 12:40:13, chạy 4 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/osm_park.py bialowieza 52.762 23.867 /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/cache-bialowieza paper/j1/maps-forest/bialowieza paper/j1/figures --rel=252148 --find 30
```

**Kết quả**

```text
step 0: no window of 400 qualifies; the centre stays
bialowieza: AOI 90.0 km² of the 10 x 10 km window (Białowieski Park Narodowy)
15 tiles, 17974 nodes, 683 ways, 79 relations
{"name": "bialowieza", "boundary": "Białowieski Park Narodowy", "lat": 52.762, "lon": 23.867, "window_km": 10.0, "aoi_km2": 90.0, "trail_km": 121.9, "road_km": 0.0, "stream_km": 38.0, "trail_km_per_km2": 1.35, "forest_share_osm": 0.839, "water_share": 0.0, "buildings": 128, "peaks": 0, "huts_shelters": 5, "elev_min": 143, "elev_median": 165, "elev_max": 187, "slope_median_deg": 1.1, "slope_gt20_share": 0.0, "slope_gt30_share": 0.0, "cells": 3449, "cells_corridor_share": 0.23, "cells_forest_share": 0.845, "cells_water_share": 0.0, "cells_steep_share": 0.0, "cell_relief_median_m": 4, "cell_relief_p90_m": 9, "R_m": 100.0, "marsh_share_osm": 0.091, "swamp_forest_share_osm": 0.0, "wc_tree_share": 0.974, "wc_open_share": 0.022, "wc_crop_share": 0.0, "wc_built_share": 0.0, "wc_water_share": 0.0, "wc_wet_share": 0.004, "land_tree_share_wc": 0.988, "cells_open_share_wc": 0.017, "cells_hole_share": 0.017, "cells_hole_share_wc": 0.001, "cells_hole_share_osm": 0.017, "land_cells": 3391, "land_convexity": 0.955, "hole_components": 13, "holes_interior": 10, "holes_interior_ge3": 4, "land_lcc_share": 1.0, "shore_pairs_per_land_cell": 0.053, "detour_median": 1.0, "detour_p90": 1.0, "find": {"box_km": 30.0, "start": [52.762, 23.867], "windows": 400, "windows_ok": 0}}
```
