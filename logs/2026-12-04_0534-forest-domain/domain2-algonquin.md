# Miền theo lưu vực con, nước hẹp không chặn, chọn theo độ vòng

- Bắt đầu: 2026-12-04 05:49:29, chạy 8 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 uav-l2/tools/forest_domain.py paper/j1/maps-forest/algonquin-w20 --cache /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/cache-algonquin --area 25 --prefer lakes --fig paper/j1/figures/fd-algonquin-domain.png
```

**Kết quả**

```text
algonquin-w20: 134 candidates; chosen {"seed": 141, "units": 15, "land_km2": 25.631, "shore_km": 35.825, "clear_km": 30.2, "clear_share": 0.843, "ponds": 12, "detour_median": 1.0, "detour_p90": 1.524, "convexity": 0.69, "candidates": 134, "prefer": "lakes", "big_km2": 0.25, "area_km2": 25.0, "stream_km2": 0.5}
  seed 141: 25.6 km2, clear-lake shore 30.2 km of 35.8 km (84 %), ponds 12, detour p90 1.52
  seed 232: 26.1 km2, clear-lake shore 37.8 km of 45.5 km (83 %), ponds 13, detour p90 1.47
  seed 233: 27.0 km2, clear-lake shore 41.5 km of 44.9 km (92 %), ponds 8, detour p90 1.45
  seed 225: 25.4 km2, clear-lake shore 47.9 km of 53.9 km (89 %), ponds 11, detour p90 1.43
  seed 130: 25.0 km2, clear-lake shore 37.6 km of 42.4 km (89 %), ponds 7, detour p90 1.40
```
