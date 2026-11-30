# babe

- Bắt đầu: 2026-11-30 12:39:55, chạy 3 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/osm_park.py babe 22.4158 105.6079 /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/cache-babe paper/j1/maps-forest/babe paper/j1/figures --rel=7110785 --find 30
```

**Kết quả**

```text
step 0: no window of 400 qualifies; the centre stays
babe: AOI 73.6 km² of the 10 x 10 km window (Vườn quốc gia Ba Bể)
12 tiles, 11679 nodes, 204 ways, 24 relations
{"name": "babe", "boundary": "Vườn quốc gia Ba Bể", "lat": 22.4158, "lon": 105.6079, "window_km": 10.0, "aoi_km2": 73.6, "trail_km": 14.1, "road_km": 39.1, "stream_km": 28.6, "trail_km_per_km2": 0.19, "forest_share_osm": 0.804, "water_share": 0.051, "buildings": 7, "peaks": 0, "huts_shelters": 1, "elev_min": 96, "elev_median": 402, "elev_max": 1004, "slope_median_deg": 24.4, "slope_gt20_share": 0.632, "slope_gt30_share": 0.334, "cells": 2832, "cells_corridor_share": 0.125, "cells_forest_share": 0.805, "cells_water_share": 0.052, "cells_steep_share": 0.33, "cell_relief_median_m": 109, "cell_relief_p90_m": 191, "R_m": 100.0, "marsh_share_osm": 0.0, "swamp_forest_share_osm": 0.0, "wc_tree_share": 0.914, "wc_open_share": 0.043, "wc_crop_share": 0.017, "wc_built_share": 0.001, "wc_water_share": 0.042, "wc_wet_share": 0.0, "land_tree_share_wc": 0.952, "cells_open_share_wc": 0.023, "cells_hole_share": 0.053, "cells_hole_share_wc": 0.038, "cells_hole_share_osm": 0.052, "land_cells": 2682, "land_convexity": 0.795, "hole_components": 3, "holes_interior": 3, "holes_interior_ge3": 2, "land_lcc_share": 1.0, "shore_pairs_per_land_cell": 0.112, "detour_median": 1.0, "detour_p90": 1.452, "find": {"box_km": 30.0, "start": [22.4158, 105.6079], "windows": 400, "windows_ok": 0}}
```
