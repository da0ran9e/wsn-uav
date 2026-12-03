# Năng lượng cả năm, kego, rho = 5

- Bắt đầu: 2026-12-03 11:37:19, chạy 1 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/energy_year.py /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch5/p0b-kego-plan.csv /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch5/kego-rho5-devices.csv /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch5/kego-rho5-summary.txt /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch5/year-kego-rho5
```

**Kết quả**

```text
radio   L0    7588.4 kJ/yr  ns-3    7648.3  ratio 1.008  per device median 1.029 (p5 0.806, p95 1.298)
soc     L0    2652.6 kJ/yr  ns-3    2649.5  ratio 0.999  per device median 1.000 (p5 0.986, p95 1.011)
board   L0    3452.6 kJ/yr  ns-3    3452.6  ratio 1.000  per device median 1.000 (p5 1.000, p95 1.000)
vision  L0  278644.2 kJ/yr  ns-3  277338.0  ratio 0.995  per device median 0.941 (p5 0.412, p95 1.706)
lora    L0       6.4 kJ/yr  ns-3       6.4  ratio 1.000  per device median 1.000 (p5 1.000, p95 1.000)
store   L0      22.8 kJ/yr  ns-3      16.4  ratio 0.719  per device median 0.683 (p5 0.516, p95 0.986)
total   L0  292367.0 kJ/yr  ns-3  291111.1  ratio 0.996  per device median 1.007 (p5 0.592, p95 1.350)
other    cam 0 n  10530  median      356 J/yr (radio     69, vision      0)  max     7543  life median   45.8 yr, min   3.8 yr
other    cam 1 n   4631  median    45192 J/yr (radio    141, vision  44676)  max    65579  life median    0.7 yr, min   0.5 yr
gateway  cam 0 n   3158  median      387 J/yr (radio     75, vision      0)  max    22532  life median   43.7 yr, min   1.3 yr
gateway  cam 1 n   1349  median    45254 J/yr (radio    177, vision  44676)  max    61428  life median    0.7 yr, min   0.5 yr
CL       cam 0 n    640  median      371 J/yr (radio     69, vision      0)  max     5521  life median   44.7 yr, min   5.2 yr
CL       cam 1 n    248  median    45213 J/yr (radio    146, vision  44676)  max    49010  life median    0.7 yr, min   0.6 yr
CH       cam 0 n     11  median      863 J/yr (radio     69, vision      0)  max    25349  life median   25.8 yr, min   1.2 yr
CH       cam 1 n      2  median    45695 J/yr (radio    136, vision  44676)  max    45708  life median    0.7 yr, min   0.7 yr
AI       cam 0 n     11  median    23936 J/yr (radio  20908, vision      0)  max    26870  life median    1.2 yr, min   1.1 yr
AI       cam 1 n      7  median    61208 J/yr (radio  14158, vision  44676)  max    71339  life median    0.5 yr, min   0.4 yr
all      cam 0 n  14350  median      358 J/yr (radio     70, vision      0)  max    26870  life median   45.6 yr, min   1.1 yr
all      cam 1 n   6237  median    45199 J/yr (radio    145, vision  44676)  max    71339  life median    0.7 yr, min   0.4 yr
```
