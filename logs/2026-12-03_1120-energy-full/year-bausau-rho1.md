# Năng lượng cả năm, bausau, rho = 1

- Bắt đầu: 2026-12-03 11:34:57, chạy 1 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/energy_year.py /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/p0b-bausau-plan.csv /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/bausau-rho1-devices.csv /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/bausau-rho1-summary.txt /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/year-bausau-rho1
```

**Kết quả**

```text
radio   L0    3479.1 kJ/yr  ns-3    3557.4  ratio 1.023  per device median 1.031 (p5 0.860, p95 1.292)
soc     L0    2492.1 kJ/yr  ns-3    2491.0  ratio 1.000  per device median 1.000 (p5 0.995, p95 1.006)
board   L0    3557.6 kJ/yr  ns-3    3557.6  ratio 1.000  per device median 1.000 (p5 1.000, p95 1.000)
vision  L0   84490.2 kJ/yr  ns-3   83508.5  ratio 0.988  per device median 0.800 (p5 0.200, p95 2.200)
lora    L0       6.4 kJ/yr  ns-3       6.4  ratio 1.000  per device median 1.000 (p5 1.000, p95 1.000)
store   L0       9.5 kJ/yr  ns-3       8.5  ratio 0.895  per device median 0.899 (p5 0.761, p95 1.007)
total   L0   94034.9 kJ/yr  ns-3   93129.5  ratio 0.990  per device median 1.006 (p5 0.417, p95 1.583)
other    cam 0 n  10882  median      356 J/yr (radio     69, vision      0)  max     2347  life median   45.8 yr, min  11.3 yr
other    cam 1 n   4691  median    13594 J/yr (radio     82, vision  13140)  max    15325  life median    2.2 yr, min   1.9 yr
gateway  cam 0 n   3253  median      387 J/yr (radio     75, vision      0)  max     5106  life median   43.7 yr, min   5.5 yr
gateway  cam 1 n   1472  median    13634 J/yr (radio     96, vision  13140)  max    18730  life median    2.2 yr, min   1.6 yr
CL       cam 0 n    629  median      371 J/yr (radio     69, vision      0)  max     1521  life median   44.7 yr, min  16.5 yr
CL       cam 1 n    256  median    13610 J/yr (radio     82, vision  13140)  max    14484  life median    2.2 yr, min   2.0 yr
CH       cam 0 n      9  median      866 J/yr (radio     71, vision      0)  max     1667  life median   25.7 yr, min  15.3 yr
CH       cam 1 n      4  median    14116 J/yr (radio     95, vision  13140)  max    14125  life median    2.1 yr, min   2.1 yr
AI       cam 0 n      8  median     5900 J/yr (radio   4654, vision      0)  max     7430  life median    4.8 yr, min   3.9 yr
AI       cam 1 n      7  median    20546 J/yr (radio   5938, vision  13140)  max    21019  life median    1.4 yr, min   1.4 yr
all      cam 0 n  14781  median      358 J/yr (radio     70, vision      0)  max     7430  life median   45.6 yr, min   3.9 yr
all      cam 1 n   6430  median    13604 J/yr (radio     84, vision  13140)  max    21019  life median    2.2 yr, min   1.4 yr
```
