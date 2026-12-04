# Miền theo lưu vực con, cửa sổ 20 km, ưu tiên hồ rõ rệt

- Bắt đầu: 2026-12-04 05:42:10, chạy 7 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 uav-l2/tools/forest_domain.py paper/j1/maps-forest/algonquin-w20 --cache /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/cache-algonquin --area 25 --prefer lakes --fig paper/j1/figures/fd-algonquin-domain.png
```

**Kết quả**

```text
algonquin-w20: 103 candidates; chosen {"seed": 135, "units": 12, "land_km2": 27.387, "shore_km": 78.775, "clear_km": 64.425, "clear_share": 0.818, "ponds": 26, "convexity": 0.619, "candidates": 103, "prefer": "lakes", "big_km2": 0.25, "area_km2": 25.0, "stream_km2": 0.5}
  seed 135: 27.4 km2, clear-lake shore 64.4 km of 78.8 km (82 %), ponds 26
  seed 117: 25.6 km2, clear-lake shore 59.5 km of 80.6 km (74 %), ponds 33
  seed 150: 26.6 km2, clear-lake shore 57.4 km of 78.7 km (73 %), ponds 38
  seed 149: 27.3 km2, clear-lake shore 57.0 km of 73.7 km (77 %), ponds 31
  seed 129: 25.4 km2, clear-lake shore 48.0 km of 61.6 km (78 %), ponds 30
```
