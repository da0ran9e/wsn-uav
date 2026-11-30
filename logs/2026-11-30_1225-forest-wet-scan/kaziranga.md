# kaziranga

- Bắt đầu: 2026-11-30 12:40:04, chạy 6 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/osm_park.py kaziranga 26.658 93.393 /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/cache-kaziranga paper/j1/maps-forest/kaziranga paper/j1/figures --rel=9483703 --find 30
```

**Kết quả**

```text
step 0: no window of 420 qualifies; the centre stays
kaziranga: AOI 97.0 km² of the 10 x 10 km window (Kaziranga National Park)
12 tiles, 39111 nodes, 866 ways, 87 relations
{"name": "kaziranga", "boundary": "Kaziranga National Park", "lat": 26.658, "lon": 93.393, "window_km": 10.0, "aoi_km2": 97.0, "trail_km": 42.3, "road_km": 0.0, "stream_km": 35.4, "trail_km_per_km2": 0.44, "forest_share_osm": 0.158, "water_share": 0.053, "buildings": 16, "peaks": 0, "huts_shelters": 0, "elev_min": 67, "elev_median": 78, "elev_max": 101, "slope_median_deg": 2.3, "slope_gt20_share": 0.0, "slope_gt30_share": 0.0, "cells": 3736, "cells_corridor_share": 0.084, "cells_forest_share": 0.16, "cells_water_share": 0.055, "cells_steep_share": 0.0, "cell_relief_median_m": 8, "cell_relief_p90_m": 14, "R_m": 100.0, "marsh_share_osm": 0.04, "swamp_forest_share_osm": 0.0, "wc_tree_share": 0.652, "wc_open_share": 0.319, "wc_crop_share": 0.262, "wc_built_share": 0.0, "wc_water_share": 0.027, "wc_wet_share": 0.002, "land_tree_share_wc": 0.677, "cells_open_share_wc": 0.303, "cells_hole_share": 0.076, "cells_hole_share_wc": 0.022, "cells_hole_share_osm": 0.075, "land_cells": 3451, "land_convexity": 0.922, "hole_components": 99, "holes_interior": 86, "holes_interior_ge3": 16, "land_lcc_share": 0.999, "shore_pairs_per_land_cell": 0.318, "detour_median": 1.0, "detour_p90": 1.04, "find": {"box_km": 30.0, "start": [26.658, 93.393], "windows": 420, "windows_ok": 0}}
```
