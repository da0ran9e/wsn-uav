# Năng lượng cả năm, Kẻ Gỗ, rho = 1: mức 0 trên lịch và mức 1 (ns-3)

- Bắt đầu: 2026-12-03 11:32:02, chạy 1 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/energy_year.py /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/p0b-kego-plan.csv /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/kego-rho1-devices.csv /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/kego-rho1-summary.txt /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/year-kego-rho1
```

**Kết quả**

```text
radio   L0    3256.3 kJ/yr  ns-3    3328.0  ratio 1.022  per device median 1.031 (p5 0.860, p95 1.294)
soc     L0    2412.1 kJ/yr  ns-3    2411.1  ratio 1.000  per device median 1.000 (p5 0.994, p95 1.006)
board   L0    3452.6 kJ/yr  ns-3    3452.6  ratio 1.000  per device median 1.000 (p5 1.000, p95 1.000)
vision  L0   81954.2 kJ/yr  ns-3   80964.2  ratio 0.988  per device median 0.800 (p5 0.200, p95 2.200)
lora    L0       6.4 kJ/yr  ns-3       6.4  ratio 1.000  per device median 1.000 (p5 1.000, p95 1.000)
store   L0      11.2 kJ/yr  ns-3       9.9  ratio 0.879  per device median 0.868 (p5 0.785, p95 1.001)
total   L0   91092.8 kJ/yr  ns-3   90172.2  ratio 0.990  per device median 1.006 (p5 0.417, p95 1.583)
other    cam 0 n  10530  median      356 J/yr (radio     69, vision      0)  max     2070  life median   45.8 yr, min  12.7 yr
other    cam 1 n   4631  median    13594 J/yr (radio     82, vision  13140)  max    17364  life median    2.2 yr, min   1.7 yr
gateway  cam 0 n   3158  median      387 J/yr (radio     75, vision      0)  max     5043  life median   43.7 yr, min   5.6 yr
gateway  cam 1 n   1349  median    13635 J/yr (radio     98, vision  13140)  max    17296  life median    2.2 yr, min   1.7 yr
CL       cam 0 n    640  median      371 J/yr (radio     69, vision      0)  max     1945  life median   44.7 yr, min  13.4 yr
CL       cam 1 n    248  median    13610 J/yr (radio     82, vision  13140)  max    14973  life median    2.2 yr, min   2.0 yr
CH       cam 0 n     11  median      863 J/yr (radio     69, vision      0)  max     6319  life median   25.8 yr, min   4.5 yr
CH       cam 1 n      2  median    14109 J/yr (radio     89, vision  13140)  max    14115  life median    2.1 yr, min   2.1 yr
AI       cam 0 n     11  median     5840 J/yr (radio   4607, vision      0)  max     6393  life median    4.9 yr, min   4.5 yr
AI       cam 1 n      7  median    17691 J/yr (radio   3360, vision  13140)  max    19722  life median    1.7 yr, min   1.5 yr
all      cam 0 n  14350  median      358 J/yr (radio     70, vision      0)  max     6393  life median   45.6 yr, min   4.5 yr
all      cam 1 n   6237  median    13602 J/yr (radio     83, vision  13140)  max    19722  life median    2.2 yr, min   1.5 yr
```
