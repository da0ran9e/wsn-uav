# Pha 2: bộ điều khiển xác minh, 1000 nhiệm vụ, Kẻ Gỗ 200, tám chính sách và chặn dưới

- Bắt đầu: 2026-12-08 04:16:54, chạy 21 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav/paper/j1/analysis`

**Lệnh**

```bash
python3 p2_verify.py /tmp/claude-0/s/300327426531/scratchpad/steps493 /tmp/claude-0/s/300327426531/scratchpad/forest /tmp/claude-0/s/300327426531/scratchpad/p2 --missions 1000 --seed 1
```

**Kết quả**

```text
{"map": "pl-kego-200-disc", "missions": 1000, "skipped_no_record": 2, "bound": {"found": 1.0, "mean_found_min": 13.58, "p50_min": 13.59, "p90_min": 16.07, "p95_min": 16.73, "verifications": 1.0, "km": 4.391, "waits": 0.0, "redirects": 0.0, "swaps": 0.0}, "oracle": {"found": 1.0, "mean_found_min": 19.27, "p50_min": 19.36, "p90_min": 25.3, "p95_min": 26.16, "verifications": 1.0, "km": 4.391, "waits": 0.0, "redirects": 0.0, "swaps": 0.0}, "weight": {"found": 0.967, "mean_found_min": 30.9, "p50_min": 23.65, "p90_min": 65.75, "p95_min": 113.57, "verifications": 6.515, "km": 15.997, "waits": 0.0, "redirects": 0.0, "swaps": 0.452}, "greedy": {"found": 0.981, "mean_found_min": 29.51, "p50_min": 22.47, "p90_min": 58.82, "p95_min": 91.16, "verifications": 7.529, "km": 12.098, "waits": 0.0, "redirects": 0.0, "swaps": 0.354}, "plan": {"found": 0.982, "mean_found_min": 27.48, "p50_min": 20.18, "p90_min": 55.9, "p95_min": 85.61, "verifications": 5.749, "km": 11.596, "waits": 4.679, "redirects": 1.079, "swaps": 0.317}, "plan-nowait": {"found": 0.983, "mean_found_min": 28.35, "p50_min": 21.1, "p90_min": 54.68, "p95_min": 88.16, "verifications": 7.087, "km": 11.426, "waits": 0.0, "redirects": 4.186, "swaps": 0.331}, "plan-noredirect": {"found": 0.982, "mean_found_min": 27.56, "p50_min": 20.2, "p90_min": 55.91, "p95_min": 85.39, "verifications": 5.757, "km": 11.649, "waits": 4.669, "redirects": 0.0, "swaps": 0.319}, "plan-only": {"found": 0.982, "mean_found_min": 29.92, "p50_min": 22.69, "p90_min": 56.78, "p95_min": 89.78, "verifications": 7.707, "km": 12.126, "waits": 0.0, "redirects": 0.0, "swaps": 0.353}, "plan-ground": {"found": 0.982, "mean_found_min": 29.45, "p50_min": 23.89, "p90_min": 59.22, "p95_min": 89.69, "verifications": 5.575, "km": 8.962, "waits": 4.835, "redirects": 1.644, "swaps": 0.265}}
```
