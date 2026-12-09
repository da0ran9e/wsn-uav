# N6: năng lượng năm từng thiết bị, hai mức (kỳ vọng trên lịch và ns-3), theo vai trò

- Bắt đầu: 2026-12-08 15:12:29, chạy 0 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/energy_year.py /tmp/claude-0/s/300327426531/scratchpad/n6py/pl-kego-200-disc-plan.csv /tmp/claude-0/s/300327426531/scratchpad/n6py/pl-kego-200-disc-rho1-devices.csv /tmp/claude-0/s/300327426531/scratchpad/n6py/pl-kego-200-disc-rho1-summary.txt /tmp/claude-0/s/300327426531/scratchpad/n6py/year-kego200-rho1
```

**Kết quả**

```text
radio   L0     936.4 kJ/yr  ns-3     968.8  ratio 1.035  per device median 1.052 (p5 0.883, p95 1.344)
soc     L0     593.8 kJ/yr  ns-3     593.5  ratio 1.000  per device median 1.000 (p5 0.992, p95 1.008)
board   L0     833.8 kJ/yr  ns-3     833.8  ratio 1.000  per device median 1.000 (p5 1.000, p95 1.000)
vision  L0   19802.0 kJ/yr  ns-3   19976.6  ratio 1.009  per device median 1.000 (p5 0.200, p95 2.000)
lora    L0       8.9 kJ/yr  ns-3       8.9  ratio 1.000  per device median 1.000 (p5 1.000, p95 1.000)
store   L0       4.6 kJ/yr  ns-3       4.3  ratio 0.925  per device median 0.939 (p5 0.863, p95 0.963)
total   L0   22179.4 kJ/yr  ns-3   22385.9  ratio 1.009  per device median 1.012 (p5 0.418, p95 1.583)
other    cam 0 n   2486  median      360 J/yr (radio     73, vision      0)  max     2850  life median   45.5 yr, min   9.5 yr
other    cam 1 n   1070  median    13605 J/yr (radio     93, vision  13140)  max    15261  life median    2.2 yr, min   1.9 yr
gateway  cam 0 n    811  median      396 J/yr (radio     84, vision      0)  max     2633  life median   43.1 yr, min  10.2 yr
gateway  cam 1 n    346  median    13659 J/yr (radio    120, vision  13140)  max    16351  life median    2.1 yr, min   1.8 yr
CL       cam 0 n    150  median      376 J/yr (radio     74, vision      0)  max     1811  life median   44.4 yr, min  14.2 yr
CL       cam 1 n     83  median    13631 J/yr (radio    103, vision  13140)  max    14772  life median    2.2 yr, min   2.0 yr
CH       cam 0 n     10  median      867 J/yr (radio     72, vision      0)  max     4019  life median   25.7 yr, min   6.9 yr
CH       cam 1 n      8  median    14119 J/yr (radio     99, vision  13140)  max    16767  life median    2.1 yr, min   1.8 yr
AI       cam 0 n      7  median     3424 J/yr (radio   2424, vision      0)  max     3924  life median    8.1 yr, min   7.1 yr
all      cam 0 n   3464  median      366 J/yr (radio     74, vision      0)  max     4019  life median   45.0 yr, min   6.9 yr
all      cam 1 n   1507  median    13615 J/yr (radio     95, vision  13140)  max    16767  life median    2.2 yr, min   1.8 yr
```
