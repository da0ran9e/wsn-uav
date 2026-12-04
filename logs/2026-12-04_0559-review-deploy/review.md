# Bước 2: kiểm cách rải thiết bị, camera, đường mòn và suối, CH tới trạm gốc

- Bắt đầu: 2026-12-04 05:59:07, chạy 33 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
SIGDROP_R=105 python3 paper/j1/analysis/review_deploy_1204.py /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest logs/2026-12-04_0559-review-deploy
```

**Kết quả**

```text
{"site": "kego", "devices": 20299, "land_km2": 25.64, "density": 792, "nn_m": {"p5": 4.6, "median": 16.5, "p95": 35.0, "under5_share": 0.059}, "per_cell": {"min": 8, "median": 23.0, "max": 39, "cv": 0.228}, "gap_m": {"p99": 43.7, "max": 79.9}, "neighbours_RL": {"min": 2, "median": 27.0, "under5": 7}, "cameras": 6148, "camera_density": 240, "land_within_pir": 0.1049, "cameras_per_km_walked": 5.8, "stream_km": 14.2, "trail_km": 0.0, "near_stream": {"land": 0.069, "devices": 0.063}, "near_trail": {"land": 0.0, "devices": 0.0}, "ch_bs_km": {"min": 1.95, "median": 4.42, "max": 6.7, "within_860": 0, "within_2050": 1}, "inside_bs": [1455, -3465], "ch_inside_km": {"median": 2.32, "max": 3.1, "within_860": 0, "within_2050": 4}, "clusters": 13}
{"site": "algonquin", "devices": 20375, "land_km2": 25.89, "density": 787, "nn_m": {"p5": 4.7, "median": 16.6, "p95": 34.7, "under5_share": 0.059}, "per_cell": {"min": 8, "median": 22.0, "max": 37, "cv": 0.227}, "gap_m": {"p99": 43.3, "max": 94.0}, "neighbours_RL": {"min": 3, "median": 27.0, "under5": 4}, "cameras": 6167, "camera_density": 238, "land_within_pir": 0.1045, "cameras_per_km_walked": 5.7, "stream_km": 6.6, "trail_km": 3.8, "near_stream": {"land": 0.033, "devices": 0.032}, "near_trail": {"land": 0.014, "devices": 0.015}, "ch_bs_km": {"min": 2.66, "median": 5.35, "max": 7.47, "within_860": 0, "within_2050": 0}, "inside_bs": [-5274, 4725], "ch_inside_km": {"median": 1.89, "max": 3.11, "within_860": 1, "within_2050": 7}, "clusters": 13}
{"site": "bausau", "devices": 20711, "land_km2": 25.38, "density": 816, "nn_m": {"p5": 4.5, "median": 16.4, "p95": 34.4, "under5_share": 0.063}, "per_cell": {"min": 11, "median": 23.0, "max": 38, "cv": 0.208}, "gap_m": {"p99": 43.2, "max": 105.0}, "neighbours_RL": {"min": 4, "median": 28.0, "under5": 1}, "cameras": 6275, "camera_density": 247, "land_within_pir": 0.1062, "cameras_per_km_walked": 5.9, "stream_km": 24.0, "trail_km": 12.1, "near_stream": {"land": 0.114, "devices": 0.104}, "near_trail": {"land": 0.042, "devices": 0.043}, "ch_bs_km": {"min": 2.31, "median": 4.08, "max": 7.04, "within_860": 0, "within_2050": 0}, "inside_bs": [1728, -1102], "ch_inside_km": {"median": 1.97, "max": 3.06, "within_860": 2, "within_2050": 7}, "clusters": 13}
figures ok
```
