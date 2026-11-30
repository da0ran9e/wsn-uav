# mask-bausau

- Bắt đầu: 2026-11-30 15:04:54, chạy 4 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/osm_park.py bausau 11.4589 107.3454 /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/cache-bausau paper/j1/maps-forest/bausau paper/j1/figures --rel 7090891 --find 30 --mask
```

**Kết quả**

```text
step 0: no window of 420 qualifies; the centre stays
bausau: AOI 98.6 km² of the 10 x 10 km window (Vườn quốc gia Cát Tiên)
12 tiles, 1377 nodes, 30 ways, 2 relations
{"name": "bausau", "boundary": "Vườn quốc gia Cát Tiên", "lat": 11.4589, "lon": 107.3454, "window_km": 10.0, "aoi_km2": 98.6, "trail_km": 18.7, "road_km": 0.0, "stream_km": 6.5, "trail_km_per_km2": 0.19, "forest_share_osm": 0.0, "water_share": 0.013, "buildings": 3, "peaks": 0, "huts_shelters": 0, "elev_min": 112, "elev_median": 160, "elev_max": 325, "slope_median_deg": 6.1, "slope_gt20_share": 0.103, "slope_gt30_share": 0.014, "cells": 3805, "cells_corridor_share": 0.036, "cells_forest_share": 0.0, "cells_water_share": 0.012, "cells_steep_share": 0.017, "cell_relief_median_m": 23, "cell_relief_p90_m": 65, "R_m": 100.0, "marsh_share_osm": 0.0, "swamp_forest_share_osm": 0.0, "wc_tree_share": 0.882, "wc_open_share": 0.118, "wc_crop_share": 0.015, "wc_built_share": 0.0, "wc_water_share": 0.0, "wc_wet_share": 0.0, "land_tree_share_wc": 0.892, "cells_open_share_wc": 0.118, "cells_hole_share": 0.012, "cells_hole_share_wc": 0.001, "cells_hole_share_osm": 0.012, "land_cells": 3759, "land_convexity": 0.976, "hole_components": 3, "holes_interior": 3, "holes_interior_ge3": 3, "land_lcc_share": 1.0, "shore_pairs_per_land_cell": 0.031, "detour_median": 1.0, "detour_p90": 1.0, "find": {"box_km": 30.0, "start": [11.4589, 107.3454], "windows": 420, "windows_ok": 0}}
```
