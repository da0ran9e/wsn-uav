# Cửa sổ 20 km quanh tâm cũ của Algonquin, có mask

- Bắt đầu: 2026-12-04 05:39:23, chạy 134 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/osm_park.py algonquin-w20 45.74675 -78.62828 /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/cache-algonquin paper/j1/maps-forest/algonquin-w20 paper/j1/figures --size 20 --rel 910784 --mask 2>&1 | tail -12
```

**Kết quả**

```text
algonquin-w20: AOI 400.0 km² of the 20 x 20 km window (Algonquin Provincial Park)
54 tiles, 50596 nodes, 981 ways, 56 relations
{"name": "algonquin-w20", "boundary": "Algonquin Provincial Park", "lat": 45.74675, "lon": -78.62828, "window_km": 20.0, "aoi_km2": 400.0, "trail_km": 91.0, "road_km": 0.0, "stream_km": 159.0, "trail_km_per_km2": 0.23, "forest_share_osm": 0.668, "water_share": 0.133, "buildings": 0, "peaks": 0, "huts_shelters": 0, "elev_min": 378, "elev_median": 433, "elev_max": 557, "slope_median_deg": 3.5, "slope_gt20_share": 0.005, "slope_gt30_share": 0.0, "cells": 15361, "cells_corridor_share": 0.047, "cells_forest_share": 0.667, "cells_water_share": 0.133, "cells_steep_share": 0.0, "cell_relief_median_m": 16, "cell_relief_p90_m": 34, "R_m": 100.0, "marsh_share_osm": 0.055, "swamp_forest_share_osm": 0.0, "wc_tree_share": 0.829, "wc_open_share": 0.016, "wc_crop_share": 0.0, "wc_built_share": 0.0, "wc_water_share": 0.137, "wc_wet_share": 0.017, "land_tree_share_wc": 0.971, "cells_open_share_wc": 0.008, "cells_hole_share": 0.172, "cells_hole_share_wc": 0.149, "cells_hole_share_osm": 0.141, "land_cells": 12720, "land_convexity": 0.828, "hole_components": 158, "holes_interior": 140, "holes_interior_ge3": 50, "land_lcc_share": 0.997, "shore_pairs_per_land_cell": 0.338, "detour_median": 1.023, "detour_p90": 1.243, "find": null}
```
