# Miền theo lưu vực con, nước hẹp không chặn, chọn theo độ vòng

- Bắt đầu: 2026-12-04 05:49:37, chạy 3 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 uav-l2/tools/forest_domain.py paper/j1/maps-forest/bausau --cache /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/cache-bausau --area 25 --prefer none --fig paper/j1/figures/fd-bausau-domain.png
```

**Kết quả**

```text
bausau: 72 candidates; chosen {"seed": 43, "units": 29, "land_km2": 25.347, "shore_km": 0.825, "clear_km": 0.825, "clear_share": 1.0, "ponds": 0, "detour_median": 1.0, "detour_p90": 1.0, "convexity": 0.789, "candidates": 72, "prefer": "none", "big_km2": 0.25, "area_km2": 25.0, "stream_km2": 0.5}
  seed 8: 25.7 km2, clear-lake shore 7.8 km of 8.9 km (88 %), ponds 1, detour p90 1.14
  seed 5: 25.5 km2, clear-lake shore 5.9 km of 5.9 km (100 %), ponds 0, detour p90 1.12
  seed 64: 25.6 km2, clear-lake shore 8.2 km of 9.3 km (88 %), ponds 1, detour p90 1.07
  seed 75: 25.8 km2, clear-lake shore 8.2 km of 8.6 km (95 %), ponds 1, detour p90 1.06
  seed 19: 25.6 km2, clear-lake shore 7.8 km of 9.7 km (81 %), ponds 1, detour p90 1.06
```
