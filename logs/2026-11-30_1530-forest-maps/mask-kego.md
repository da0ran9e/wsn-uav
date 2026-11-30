# mask-kego

- Bắt đầu: 2026-11-30 15:04:40, chạy 9 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/osm_park.py kego 18.1134 105.964 /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/cache-kego paper/j1/maps-forest/kego paper/j1/figures --rel 17361701 --find 30 --mask
```

**Kết quả**

```text
step 0: 75 of 420 windows qualify; centre 18.15815, 105.95073
kego: AOI 80.7 km² of the 10 x 10 km window (Khu bảo tồn thiên nhiên Kẻ Gỗ)
12 tiles, 4768 nodes, 151 ways, 15 relations
{"name": "kego", "boundary": "Khu bảo tồn thiên nhiên Kẻ Gỗ", "lat": 18.15815, "lon": 105.95073, "window_km": 10.0, "aoi_km2": 80.7, "trail_km": 0.4, "road_km": 1.1, "stream_km": 14.7, "trail_km_per_km2": 0.0, "forest_share_osm": 0.772, "water_share": 0.0, "buildings": 16, "peaks": 0, "huts_shelters": 0, "elev_min": 14, "elev_median": 65, "elev_max": 470, "slope_median_deg": 9.2, "slope_gt20_share": 0.119, "slope_gt30_share": 0.01, "cells": 3118, "cells_corridor_share": 0.004, "cells_forest_share": 0.774, "cells_water_share": 0.0, "cells_steep_share": 0.011, "cell_relief_median_m": 37, "cell_relief_p90_m": 75, "R_m": 100.0, "marsh_share_osm": 0.0, "swamp_forest_share_osm": 0.0, "wc_tree_share": 0.733, "wc_open_share": 0.049, "wc_crop_share": 0.007, "wc_built_share": 0.0, "wc_water_share": 0.217, "wc_wet_share": 0.0, "land_tree_share_wc": 0.925, "cells_open_share_wc": 0.025, "cells_hole_share": 0.215, "cells_hole_share_wc": 0.215, "cells_hole_share_osm": 0.0, "land_cells": 2449, "land_convexity": 0.697, "hole_components": 11, "holes_interior": 10, "holes_interior_ge3": 3, "land_lcc_share": 0.999, "shore_pairs_per_land_cell": 0.275, "detour_median": 1.111, "detour_p90": 2.372, "find": {"box_km": 30.0, "start": [18.1134, 105.964], "windows": 420, "windows_ok": 75, "lat": 18.15815, "lon": 105.95073, "inside": 0.807, "hole_share": 0.217, "tree_share_land": 0.934, "shore_km_per_km2": 1.4}}
```
