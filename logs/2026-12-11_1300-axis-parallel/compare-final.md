# Bản cũ, đường men biên (khoảng lùi 2) và đường khép vòng không có lượt song song, 12 bản đồ

- Bắt đầu: 2026-12-11 13:17:40, chạy 36 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-11_1300-axis-parallel/compare_routes.py logs/2026-12-11_1300-axis-parallel/compare-final.json --slack=2 --ablation
```

**Kết quả**

```text
pl-kego-100-disc       old        total  21.8 km (flight  11.8, transit   0.0, legs  0, U 0) t90  5.1 min off 1.26/3 K 12 cv 0.14 viol 1 hull 0.67 entries 1.00/1 0.1s
pl-kego-100-disc       passes-s2  total  20.2 km (flight  10.3, transit   0.0, legs  0, U 0) t90  4.8 min off 1.34/3 K 12 cv 0.14 viol 3 hull 0.67 entries 1.00/1 0.1s
pl-kego-100-disc       no-side    total  20.2 km (flight  10.3, transit   0.0, legs  0, U 0) t90  4.8 min off 1.34/3 K 12 cv 0.14 viol 3 hull 0.67 entries 1.00/1 0.1s
pl-kego-200-disc       old        total  45.0 km (flight  36.0, transit  10.4, legs  5, U 4) t90 11.8 min off 1.01/3 K 12 cv 0.09 viol 0 hull 0.66 entries 1.00/1 0.3s
pl-kego-200-disc       passes-s2  total  32.9 km (flight  28.9, transit   7.6, legs  4, U 1) t90  8.9 min off 1.11/3 K 13 cv 0.11 viol 0 hull 0.66 entries 1.00/1 0.2s
pl-kego-200-disc       no-side    total  32.9 km (flight  28.9, transit   7.6, legs  4, U 1) t90  8.9 min off 1.11/3 K 13 cv 0.11 viol 0 hull 0.66 entries 1.00/1 0.2s
pl-kego-400-disc       old        total  65.7 km (flight  56.2, transit  17.9, legs 11, U 8) t90 17.5 min off 0.97/3 K 12 cv 0.14 viol 2 hull 0.53 entries 1.00/1 1.2s
pl-kego-400-disc       passes-s2  total  38.8 km (flight  35.5, transit   7.0, legs  7, U 1) t90 11.2 min off 1.08/3 K 12 cv 0.17 viol 0 hull 0.71 entries 1.00/1 0.8s
pl-kego-400-disc       no-side    total  57.0 km (flight  52.1, transit  19.4, legs 11, U 4) t90 14.3 min off 1.01/3 K 14 cv 0.28 viol 1 hull 0.61 entries 1.00/1 1.0s
pl-kego-816-disc       old        total  60.9 km (flight  51.5, transit  15.8, legs 12, U 5) t90 16.5 min off 1.28/4 K 13 cv 0.12 viol 0 hull 0.68 entries 1.00/1 3.1s
pl-kego-816-disc       passes-s2  total  42.6 km (flight  38.0, transit   9.1, legs  8, U 3) t90 11.1 min off 1.46/4 K 13 cv 0.20 viol 0 hull 0.66 entries 1.00/1 2.4s
pl-kego-816-disc       no-side    total  55.6 km (flight  51.6, transit  17.3, legs 11, U 7) t90 15.7 min off 1.37/4 K 13 cv 0.26 viol 2 hull 0.52 entries 1.15/2 3.4s
pl-algonquin-100-disc  old        total  41.6 km (flight  31.6, transit   9.9, legs  5, U 2) t90 10.4 min off 0.77/3 K 13 cv 0.17 viol 1 hull 0.65 entries 1.00/1 0.1s
pl-algonquin-100-disc  passes-s2  total  35.5 km (flight  28.8, transit  12.8, legs  6, U 3) t90  8.3 min off 1.12/3 K 11 cv 0.12 viol 4 hull 0.67 entries 1.18/2 0.1s
pl-algonquin-100-disc  no-side    total  35.5 km (flight  28.8, transit  12.8, legs  6, U 3) t90  8.3 min off 1.12/3 K 11 cv 0.12 viol 4 hull 0.67 entries 1.18/2 0.1s
pl-algonquin-200-disc  old        total  46.7 km (flight  35.0, transit   8.0, legs  7, U 5) t90 11.3 min off 0.98/3 K 13 cv 0.11 viol 0 hull 0.66 entries 1.00/1 0.3s
pl-algonquin-200-disc  passes-s2  total  34.9 km (flight  30.2, transit   7.6, legs  4, U 2) t90  9.1 min off 1.08/3 K 13 cv 0.16 viol 0 hull 0.66 entries 1.00/1 0.2s
pl-algonquin-200-disc  no-side    total  40.9 km (flight  36.2, transit  12.8, legs  7, U 4) t90  9.7 min off 1.11/3 K 13 cv 0.18 viol 0 hull 0.66 entries 1.08/2 0.3s
pl-algonquin-400-disc  old        total  58.9 km (flight  46.3, transit  12.1, legs  8, U 5) t90 15.6 min off 1.07/3 K 12 cv 0.17 viol 1 hull 0.54 entries 1.17/2 1.2s
pl-algonquin-400-disc  passes-s2  total  43.5 km (flight  38.5, transit  12.4, legs 10, U 1) t90 11.9 min off 1.26/3 K 13 cv 0.25 viol 0 hull 0.66 entries 1.00/1 0.8s
pl-algonquin-400-disc  no-side    total  49.6 km (flight  44.6, transit  15.5, legs 10, U 2) t90 13.7 min off 1.13/3 K 14 cv 0.27 viol 1 hull 0.60 entries 1.00/1 1.0s
pl-algonquin-816-disc  old        total  69.2 km (flight  57.0, transit  17.3, legs 13, U 8) t90 18.7 min off 1.24/4 K 12 cv 0.18 viol 1 hull 0.56 entries 1.00/1 3.2s
pl-algonquin-816-disc  passes-s2  total  45.3 km (flight  40.4, transit   9.3, legs  8, U 3) t90 12.2 min off 1.46/4 K 13 cv 0.15 viol 1 hull 0.63 entries 1.00/1 2.2s
pl-algonquin-816-disc  no-side    total  62.9 km (flight  58.0, transit  23.6, legs 13, U 5) t90 17.7 min off 1.33/4 K 12 cv 0.25 viol 1 hull 0.64 entries 1.08/2 2.5s
pl-bausau-100-disc     old        total  31.2 km (flight  22.1, transit   7.9, legs  3, U 1) t90  8.1 min off 1.17/3 K 11 cv 0.09 viol 1 hull 0.66 entries 1.00/1 0.1s
pl-bausau-100-disc     passes-s2  total  17.5 km (flight  12.9, transit   0.0, legs  0, U 0) t90  4.7 min off 1.13/3 K 11 cv 0.16 viol 0 hull 0.67 entries 1.00/1 0.1s
pl-bausau-100-disc     no-side    total  24.5 km (flight  15.8, transit   3.5, legs  2, U 0) t90  5.5 min off 1.22/3 K 12 cv 0.17 viol 2 hull 0.65 entries 1.00/1 0.1s
pl-bausau-200-disc     old        total  45.8 km (flight  37.7, transit  13.5, legs  8, U 4) t90 11.2 min off 0.98/3 K 13 cv 0.24 viol 1 hull 0.63 entries 1.00/1 0.3s
pl-bausau-200-disc     passes-s2  total  30.6 km (flight  24.9, transit   4.5, legs  4, U 3) t90  8.2 min off 1.23/3 K 12 cv 0.13 viol 0 hull 0.65 entries 1.00/1 0.2s
pl-bausau-200-disc     no-side    total  40.9 km (flight  36.0, transit  12.5, legs  7, U 5) t90  9.9 min off 1.07/3 K 12 cv 0.10 viol 0 hull 0.67 entries 1.00/1 0.2s
pl-bausau-400-disc     old        total  59.0 km (flight  48.3, transit  18.2, legs 11, U 5) t90 14.9 min off 1.15/3 K 14 cv 0.22 viol 0 hull 0.65 entries 1.00/1 0.9s
pl-bausau-400-disc     passes-s2  total  33.5 km (flight  29.3, transit   2.7, legs  3, U 0) t90 10.1 min off 1.06/3 K 13 cv 0.16 viol 0 hull 0.73 entries 1.00/1 0.7s
pl-bausau-400-disc     no-side    total  52.7 km (flight  48.4, transit  19.2, legs 10, U 8) t90 13.9 min off 1.25/3 K 13 cv 0.20 viol 0 hull 0.67 entries 1.00/1 0.7s
pl-bausau-816-disc     old        total  64.0 km (flight  54.6, transit  21.5, legs 10, U 4) t90 16.0 min off 1.38/4 K 12 cv 0.27 viol 1 hull 0.61 entries 1.00/1 3.3s
pl-bausau-816-disc     passes-s2  total  36.3 km (flight  32.0, transit   4.4, legs  6, U 1) t90 10.8 min off 1.38/4 K 13 cv 0.15 viol 0 hull 0.69 entries 1.00/1 2.1s
pl-bausau-816-disc     no-side    total  52.7 km (flight  46.8, transit  15.1, legs  9, U 6) t90 14.4 min off 1.49/4 K 12 cv 0.18 viol 1 hull 0.60 entries 1.17/2 2.6s
```
