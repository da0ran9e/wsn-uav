# Chọn miền theo lưu vực con, ưu tiên hồ rõ rệt (Bàu Sấu: đối chứng không hồ)

- Bắt đầu: 2026-12-04 05:34:55, chạy 15 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
for x in 'kego lakes' 'algonquin lakes' 'bausau none'; do set -- $x; python3 uav-l2/tools/forest_domain.py paper/j1/maps-forest/$1 --cache /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/cache-$1 --area 25 --prefer $2 --fig paper/j1/figures/fd-$1-domain.png; done
```

**Kết quả**

```text
Traceback (most recent call last):
  File "/home/user/wsn-uav/uav-l2/tools/forest_domain.py", line 271, in <module>
    main()
  File "/home/user/wsn-uav/uav-l2/tools/forest_domain.py", line 253, in main
    assert cands, "no candidate domain near the area asked"
           ^^^^^
AssertionError: no candidate domain near the area asked
Traceback (most recent call last):
  File "/home/user/wsn-uav/uav-l2/tools/forest_domain.py", line 271, in <module>
    main()
  File "/home/user/wsn-uav/uav-l2/tools/forest_domain.py", line 253, in main
    assert cands, "no candidate domain near the area asked"
           ^^^^^
AssertionError: no candidate domain near the area asked
bausau: 72 candidates; chosen {"seed": 43, "units": 29, "land_km2": 25.347, "shore_km": 1.0, "clear_km": 1.0, "clear_share": 1.0, "ponds": 0, "convexity": 0.789, "candidates": 72, "prefer": "none", "big_km2": 0.25, "area_km2": 25.0, "stream_km2": 0.5}
  seed 51: 25.3 km2, clear-lake shore 9.8 km of 13.0 km (76 %), ponds 1
  seed 59: 25.7 km2, clear-lake shore 9.8 km of 13.0 km (76 %), ponds 1
  seed 60: 26.5 km2, clear-lake shore 9.8 km of 13.0 km (76 %), ponds 1
  seed 66: 25.7 km2, clear-lake shore 9.8 km of 13.0 km (76 %), ponds 1
  seed 68: 25.4 km2, clear-lake shore 9.8 km of 11.4 km (86 %), ponds 1
```
