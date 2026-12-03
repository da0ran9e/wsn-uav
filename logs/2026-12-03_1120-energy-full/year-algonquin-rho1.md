# Năng lượng cả năm, algonquin, rho = 1

- Bắt đầu: 2026-12-03 11:33:33, chạy 1 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/energy_year.py /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/p0b-algonquin-plan.csv /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/algonquin-rho1-devices.csv /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/algonquin-rho1-summary.txt /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/year-algonquin-rho1
```

**Kết quả**

```text
radio   L0    3249.9 kJ/yr  ns-3    3326.1  ratio 1.023  per device median 1.030 (p5 0.861, p95 1.294)
soc     L0    2393.7 kJ/yr  ns-3    2392.8  ratio 1.000  per device median 1.000 (p5 0.995, p95 1.006)
board   L0    3423.9 kJ/yr  ns-3    3423.9  ratio 1.000  per device median 1.000 (p5 1.000, p95 1.000)
vision  L0   81178.9 kJ/yr  ns-3   80238.9  ratio 0.988  per device median 0.800 (p5 0.200, p95 2.200)
lora    L0       6.4 kJ/yr  ns-3       6.4  ratio 1.000  per device median 1.000 (p5 1.000, p95 1.000)
store   L0      10.3 kJ/yr  ns-3       9.2  ratio 0.893  per device median 0.883 (p5 0.787, p95 1.001)
total   L0   90263.0 kJ/yr  ns-3   89397.3  ratio 0.990  per device median 1.006 (p5 0.417, p95 1.583)
other    cam 0 n  10497  median      356 J/yr (radio     69, vision      0)  max     3421  life median   45.8 yr, min   8.1 yr
other    cam 1 n   4465  median    13594 J/yr (radio     82, vision  13140)  max    14873  life median    2.2 yr, min   2.0 yr
gateway  cam 0 n   3135  median      387 J/yr (radio     75, vision      0)  max     4280  life median   43.7 yr, min   6.5 yr
gateway  cam 1 n   1416  median    13635 J/yr (radio     97, vision  13140)  max    18401  life median    2.2 yr, min   1.6 yr
CL       cam 0 n    590  median      372 J/yr (radio     69, vision      0)  max     1760  life median   44.7 yr, min  14.6 yr
CL       cam 1 n    287  median    13610 J/yr (radio     82, vision  13140)  max    14950  life median    2.2 yr, min   2.0 yr
CH       cam 0 n      8  median      863 J/yr (radio     68, vision      0)  max      876  life median   25.8 yr, min  25.5 yr
CH       cam 1 n      5  median    14100 J/yr (radio     80, vision  13140)  max    14108  life median    2.1 yr, min   2.1 yr
AI       cam 0 n     12  median     5946 J/yr (radio   4683, vision      0)  max     7112  life median    4.8 yr, min   4.0 yr
AI       cam 1 n      5  median    19082 J/yr (radio   4598, vision  13140)  max    19308  life median    1.5 yr, min   1.5 yr
all      cam 0 n  14242  median      358 J/yr (radio     70, vision      0)  max     7112  life median   45.6 yr, min   4.0 yr
all      cam 1 n   6178  median    13604 J/yr (radio     84, vision  13140)  max    19308  life median    2.2 yr, min   1.5 yr
```
