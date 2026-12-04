# Lưu vực con từ địa hình và miền thử 25 km² cho ba khu (sửa: đất thoát thẳng ra hồ theo lưu vực gần nhất, bỏ lưu vực bị biên cửa sổ cắt, giữ mảnh liền lớn nhất)

- Bắt đầu: 2026-12-04 04:47:34, chạy 6 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/domain_units_1204.py /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet logs/2026-12-04_0432-review-maps/results --area 25 --stream 0.5
```

**Kết quả**

```text
{"site": "kego", "elev_min": 3, "elev_max": 470, "units": 82, "unit_km2_median": 0.06, "unit_km2_p90": 2.26, "candidate_units": 18, "candidate_land_km2": 20.83, "candidate_convexity": 0.692, "box_land_km2": 26.75, "box_convexity": 0.757}
{"site": "algonquin", "elev_min": 394, "elev_max": 557, "units": 66, "unit_km2_median": 0.03, "unit_km2_p90": 3.53, "candidate_units": 10, "candidate_land_km2": 21.45, "candidate_convexity": 0.664, "box_land_km2": 26.02, "box_convexity": 0.733}
{"site": "bausau", "elev_min": 112, "elev_max": 325, "units": 106, "unit_km2_median": 0.8, "unit_km2_p90": 1.72, "candidate_units": 29, "candidate_land_km2": 27.82, "candidate_convexity": 0.787, "box_land_km2": 26.85, "box_convexity": 0.965}
figure ok
```
