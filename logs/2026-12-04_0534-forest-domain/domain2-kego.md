# Miền theo lưu vực con, nước hẹp không chặn, chọn theo độ vòng

- Bắt đầu: 2026-12-04 05:49:21, chạy 8 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 uav-l2/tools/forest_domain.py paper/j1/maps-forest/kego-w20 --cache /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/cache-kego --area 25 --prefer lakes --fig paper/j1/figures/fd-kego-domain.png
```

**Kết quả**

```text
kego-w20: 182 candidates; chosen {"seed": 328, "units": 16, "land_km2": 25.619, "shore_km": 32.05, "clear_km": 31.2, "clear_share": 0.973, "ponds": 4, "detour_median": 1.0, "detour_p90": 1.612, "convexity": 0.717, "candidates": 182, "prefer": "lakes", "big_km2": 0.25, "area_km2": 25.0, "stream_km2": 0.5}
  seed 328: 25.6 km2, clear-lake shore 31.2 km of 32.0 km (97 %), ponds 4, detour p90 1.61
  seed 225: 26.7 km2, clear-lake shore 30.1 km of 30.5 km (99 %), ponds 2, detour p90 1.07
  seed 330: 25.8 km2, clear-lake shore 32.4 km of 32.8 km (99 %), ponds 2, detour p90 1.07
  seed 132: 25.9 km2, clear-lake shore 28.1 km of 28.5 km (99 %), ponds 2, detour p90 1.07
  seed 230: 25.1 km2, clear-lake shore 30.1 km of 30.6 km (99 %), ponds 2, detour p90 1.06
```
