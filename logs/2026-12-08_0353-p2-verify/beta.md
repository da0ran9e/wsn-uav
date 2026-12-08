# Pha 2: độ nhạy theo hệ số ngưỡng chờ beta (chính sách plan)

- Bắt đầu: 2026-12-08 04:08:53, chạy 34 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav/paper/j1/analysis`

**Lệnh**

```bash
for b in 0 0.25 0.5 2 4; do python3 p2_verify.py /tmp/claude-0/s/300327426531/scratchpad/steps493 /tmp/claude-0/s/300327426531/scratchpad/forest /tmp/claude-0/s/300327426531/scratchpad/p2/beta-$b --missions 1000 --seed 1 --policies plan --beta $b | python3 -c "import json,sys; d=json.loads(sys.stdin.read()); print('beta', '$b', d['plan'])"; done
```

**Kết quả**

```text
beta 0 {'found': 0.983, 'mean_found_min': 28.35, 'p50_min': 21.1, 'p90_min': 54.68, 'p95_min': 88.16, 'verifications': 7.087, 'km': 11.426, 'waits': 0.0, 'redirects': 4.186, 'swaps': 0.331}
beta 0.25 {'found': 0.982, 'mean_found_min': 27.27, 'p50_min': 20.05, 'p90_min': 55.55, 'p95_min': 85.61, 'verifications': 5.887, 'km': 11.401, 'waits': 3.971, 'redirects': 1.466, 'swaps': 0.317}
beta 0.5 {'found': 0.982, 'mean_found_min': 27.33, 'p50_min': 20.07, 'p90_min': 55.87, 'p95_min': 85.61, 'verifications': 5.798, 'km': 11.467, 'waits': 4.371, 'redirects': 1.23, 'swaps': 0.317}
beta 2 {'found': 0.982, 'mean_found_min': 27.75, 'p50_min': 20.21, 'p90_min': 55.98, 'p95_min': 85.61, 'verifications': 5.727, 'km': 11.787, 'waits': 4.938, 'redirects': 0.951, 'swaps': 0.325}
beta 4 {'found': 0.982, 'mean_found_min': 27.91, 'p50_min': 20.25, 'p90_min': 56.29, 'p95_min': 85.61, 'verifications': 5.683, 'km': 11.934, 'waits': 5.126, 'redirects': 0.872, 'swaps': 0.33}
```
