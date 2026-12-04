# Cửa sổ 20 km quanh tâm cũ của Kẻ Gỗ, có mask

- Bắt đầu: 2026-12-04 05:35:53, chạy 98 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/osm_park.py kego-w20 18.15815 105.95073 /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/cache-kego paper/j1/maps-forest/kego-w20 paper/j1/figures --size 20 --rel 17361701 --mask 2>&1 | tail -12
```

**Kết quả**

```text
kego-w20: AOI 242.8 km² of the 20 x 20 km window (Khu bảo tồn thiên nhiên Kẻ Gỗ)
42 tiles, 36099 nodes, 2818 ways, 33 relations
{"name": "kego-w20", "boundary": "Khu bảo tồn thiên nhiên Kẻ Gỗ", "lat": 18.15815, "lon": 105.95073, "window_km": 20.0, "aoi_km2": 242.8, "trail_km": 11.6, "road_km": 3.4, "stream_km": 39.2, "trail_km_per_km2": 0.05, "forest_share_osm": 0.846, "water_share": 0.087, "buildings": 22, "peaks": 0, "huts_shelters": 0, "elev_min": 14, "elev_median": 106, "elev_max": 507, "slope_median_deg": 10.0, "slope_gt20_share": 0.13, "slope_gt30_share": 0.013, "cells": 9335, "cells_corridor_share": 0.012, "cells_forest_share": 0.846, "cells_water_share": 0.087, "cells_steep_share": 0.016, "cell_relief_median_m": 38, "cell_relief_p90_m": 79, "R_m": 100.0, "marsh_share_osm": 0.0, "swamp_forest_share_osm": 0.0, "wc_tree_share": 0.892, "wc_open_share": 0.022, "wc_crop_share": 0.005, "wc_built_share": 0.0, "wc_water_share": 0.086, "wc_wet_share": 0.0, "land_tree_share_wc": 0.976, "cells_open_share_wc": 0.012, "cells_hole_share": 0.091, "cells_hole_share_wc": 0.085, "cells_hole_share_osm": 0.087, "land_cells": 8481, "land_convexity": 0.774, "hole_components": 10, "holes_interior": 9, "holes_interior_ge3": 4, "land_lcc_share": 0.997, "shore_pairs_per_land_cell": 0.102, "detour_median": 1.0, "detour_p90": 1.259, "find": null}
```
