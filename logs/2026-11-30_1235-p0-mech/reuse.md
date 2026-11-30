# reuse

- Bắt đầu: 2026-11-30 12:34:52, chạy 0 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/p0_mech.py reuse
```

**Kết quả**

```text
| Kênh | n | PL(1 m) dB | σ dB | tầm 90 % | tầm 50 % | d_floor | SIR N = 3 / 4 / 7 (dB) | R tối thiểu N = 3 / 4 / 7 |
|---|---|---|---|---|---|---|---|---|
| urban (ICC, river-bin) | 3.50 | 40.0 | 7.8 | 52 m | 90 m | 148 m | 2.8 / 5.9 / 11.6 | 74 m / 60 m / 41 m |
| forest VD = 1 | 2.47 | 38.2 | 4.4 | 324 m | 695 m | 1412 m | -0.3 / 1.9 / 5.9 | 706 m / 573 m / 394 m |
| forest VD = 3 | 3.04 | 34.5 | 4.4 | 144 m | 267 m | 475 m | 1.4 / 4.1 / 9.1 | 237 m / 193 m / 133 m |
| forest VD = 6 | 3.91 | 28.9 | 4.4 | 67 m | 108 m | 169 m | 4.0 / 7.5 / 13.9 | 85 m / 69 m / 47 m |
```
