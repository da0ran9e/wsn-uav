# N6: năng lượng năm từng thiết bị trên mạng dựng trong ns-3 trên kênh thật, hai mức (kỳ vọng trên lịch và ns-3), theo vai trò

- Bắt đầu: 2026-12-09 01:30:27, chạy 0 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/energy_year.py /tmp/claude-0/s/300327426531/scratchpad/n6real/pl-kego-200-disc-plan.csv /tmp/claude-0/s/300327426531/scratchpad/n6real/pl-kego-200-disc-rho1-devices.csv /tmp/claude-0/s/300327426531/scratchpad/n6real/pl-kego-200-disc-rho1-summary.txt /tmp/claude-0/s/300327426531/scratchpad/n6real/year-kego200-rho1
```

**Kết quả**

```text
radio   L0     910.3 kJ/yr  ns-3     947.7  ratio 1.041  per device median 1.063 (p5 0.878, p95 1.412)
soc     L0     592.3 kJ/yr  ns-3     591.9  ratio 0.999  per device median 1.000 (p5 0.992, p95 1.007)
board   L0     833.8 kJ/yr  ns-3     833.8  ratio 1.000  per device median 1.000 (p5 1.000, p95 1.000)
vision  L0   19802.0 kJ/yr  ns-3   19976.6  ratio 1.009  per device median 1.000 (p5 0.200, p95 2.000)
lora    L0       8.9 kJ/yr  ns-3       8.9  ratio 1.000  per device median 1.000 (p5 1.000, p95 1.000)
store   L0       5.1 kJ/yr  ns-3       4.9  ratio 0.963  per device median 0.982 (p5 0.871, p95 1.002)
total   L0   22152.3 kJ/yr  ns-3   22363.7  ratio 1.010  per device median 1.015 (p5 0.418, p95 1.583)
other    cam 0 n   2508  median      361 J/yr (radio     74, vision      0)  max     3081  life median   45.4 yr, min   8.9 yr
other    cam 1 n   1067  median    13605 J/yr (radio     92, vision  13140)  max    15112  life median    2.2 yr, min   1.9 yr
gateway  cam 0 n    789  median      399 J/yr (radio     87, vision      0)  max     3138  life median   42.9 yr, min   8.7 yr
gateway  cam 1 n    350  median    13646 J/yr (radio    108, vision  13140)  max    16335  life median    2.2 yr, min   1.8 yr
CL       cam 0 n    150  median      379 J/yr (radio     77, vision      0)  max     1479  life median   44.2 yr, min  16.9 yr
CL       cam 1 n     79  median    13626 J/yr (radio     98, vision  13140)  max    14513  life median    2.2 yr, min   2.0 yr
CH       cam 0 n      9  median     1060 J/yr (radio    249, vision      0)  max     2345  life median   22.1 yr, min  11.3 yr
CH       cam 1 n      9  median    14120 J/yr (radio    100, vision  13140)  max    14319  life median    2.1 yr, min   2.1 yr
AI       cam 0 n      8  median     3599 J/yr (radio   2581, vision      0)  max     3889  life median    7.7 yr, min   7.2 yr
AI       cam 1 n      2  median    16548 J/yr (radio   2339, vision  13140)  max    17297  life median    1.8 yr, min   1.7 yr
all      cam 0 n   3464  median      367 J/yr (radio     76, vision      0)  max     3889  life median   44.9 yr, min   7.2 yr
all      cam 1 n   1507  median    13615 J/yr (radio     95, vision  13140)  max    17297  life median    2.2 yr, min   1.7 yr
```
