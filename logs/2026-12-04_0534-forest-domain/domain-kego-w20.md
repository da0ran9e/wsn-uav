# Miền theo lưu vực con, cửa sổ 20 km, ưu tiên hồ rõ rệt

- Bắt đầu: 2026-12-04 05:42:03, chạy 8 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 uav-l2/tools/forest_domain.py paper/j1/maps-forest/kego-w20 --cache /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/cache-kego --area 25 --prefer lakes --fig paper/j1/figures/fd-kego-domain.png
```

**Kết quả**

```text
kego-w20: 178 candidates; chosen {"seed": 222, "units": 23, "land_km2": 25.831, "shore_km": 47.55, "clear_km": 47.25, "clear_share": 0.994, "ponds": 3, "convexity": 0.776, "candidates": 178, "prefer": "lakes", "big_km2": 0.25, "area_km2": 25.0, "stream_km2": 0.5}
  seed 222: 25.8 km2, clear-lake shore 47.2 km of 47.5 km (99 %), ponds 3
  seed 230: 25.1 km2, clear-lake shore 46.2 km of 46.4 km (100 %), ponds 1
  seed 225: 26.7 km2, clear-lake shore 45.4 km of 45.6 km (100 %), ponds 2
  seed 208: 26.0 km2, clear-lake shore 44.5 km of 46.6 km (96 %), ponds 11
  seed 91: 25.8 km2, clear-lake shore 42.1 km of 42.3 km (100 %), ponds 2
```
