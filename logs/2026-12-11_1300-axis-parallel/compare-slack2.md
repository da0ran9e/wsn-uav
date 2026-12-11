# Như compare-slack, vòng ngoài chỉ lùi khi một vòng vẫn với tới giữa dải

- Bắt đầu: 2026-12-11 13:13:37, chạy 53 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-11_1300-axis-parallel/compare_routes.py logs/2026-12-11_1300-axis-parallel/compare-slack2.json --slack=0,1,2
```

**Kết quả**

```text
pl-kego-100-disc       old        total  21.8 km (flight  11.8, transit   0.0, legs  0, U 0) t90  5.1 min off 1.26/3 K 12 cv 0.14 viol 1 hull 0.67 entries 1.00/1 0.1s
pl-kego-100-disc       passes-s0  total  20.2 km (flight  10.3, transit   0.0, legs  0, U 0) t90  4.8 min off 1.34/3 K 12 cv 0.14 viol 3 hull 0.67 entries 1.00/1 0.1s
pl-kego-100-disc       passes-s1  total  20.2 km (flight  10.3, transit   0.0, legs  0, U 0) t90  4.8 min off 1.34/3 K 12 cv 0.14 viol 3 hull 0.67 entries 1.00/1 0.1s
pl-kego-100-disc       passes-s2  total  20.2 km (flight  10.3, transit   0.0, legs  0, U 0) t90  4.8 min off 1.34/3 K 12 cv 0.14 viol 3 hull 0.67 entries 1.00/1 0.1s
pl-kego-200-disc       old        total  45.0 km (flight  36.0, transit  10.4, legs  5, U 4) t90 11.8 min off 1.01/3 K 12 cv 0.09 viol 0 hull 0.66 entries 1.00/1 0.3s
pl-kego-200-disc       passes-s0  total  32.9 km (flight  28.9, transit   7.6, legs  4, U 1) t90  8.9 min off 1.11/3 K 13 cv 0.11 viol 0 hull 0.66 entries 1.00/1 0.3s
pl-kego-200-disc       passes-s1  total  32.9 km (flight  28.9, transit   7.6, legs  4, U 1) t90  8.9 min off 1.11/3 K 13 cv 0.11 viol 0 hull 0.66 entries 1.00/1 0.2s
pl-kego-200-disc       passes-s2  total  32.9 km (flight  28.9, transit   7.6, legs  4, U 1) t90  8.9 min off 1.11/3 K 13 cv 0.11 viol 0 hull 0.66 entries 1.00/1 0.3s
pl-kego-400-disc       old        total  65.7 km (flight  56.2, transit  17.9, legs 11, U 8) t90 17.5 min off 0.97/3 K 12 cv 0.14 viol 2 hull 0.53 entries 1.00/1 1.4s
pl-kego-400-disc       passes-s0  total  57.8 km (flight  54.2, transit  19.9, legs 15, U 3) t90 16.7 min off 0.99/3 K 14 cv 0.25 viol 0 hull 0.65 entries 1.00/1 1.3s
pl-kego-400-disc       passes-s1  total  39.9 km (flight  36.2, transit   9.9, legs  8, U 1) t90 11.4 min off 1.14/3 K 13 cv 0.29 viol 1 hull 0.69 entries 1.00/1 1.0s
pl-kego-400-disc       passes-s2  total  38.8 km (flight  35.5, transit   7.0, legs  7, U 1) t90 11.2 min off 1.08/3 K 12 cv 0.17 viol 0 hull 0.71 entries 1.00/1 0.8s
pl-kego-816-disc       old        total  60.9 km (flight  51.5, transit  15.8, legs 12, U 5) t90 16.5 min off 1.28/4 K 13 cv 0.12 viol 0 hull 0.68 entries 1.00/1 3.9s
pl-kego-816-disc       passes-s0  total  49.7 km (flight  45.1, transit  14.4, legs 12, U 4) t90 13.3 min off 1.49/4 K 13 cv 0.19 viol 0 hull 0.66 entries 1.00/1 3.0s
pl-kego-816-disc       passes-s1  total  48.5 km (flight  43.9, transit  13.1, legs 12, U 6) t90 12.5 min off 1.48/4 K 14 cv 0.25 viol 0 hull 0.68 entries 1.00/1 2.8s
pl-kego-816-disc       passes-s2  total  46.0 km (flight  41.4, transit  10.6, legs  9, U 5) t90 11.8 min off 1.46/4 K 13 cv 0.26 viol 0 hull 0.67 entries 1.00/1 2.6s
pl-algonquin-100-disc  old        total  41.6 km (flight  31.6, transit   9.9, legs  5, U 2) t90 10.4 min off 0.77/3 K 13 cv 0.17 viol 1 hull 0.65 entries 1.00/1 0.2s
pl-algonquin-100-disc  passes-s0  total  35.5 km (flight  28.8, transit  12.8, legs  6, U 3) t90  8.3 min off 1.12/3 K 11 cv 0.12 viol 4 hull 0.67 entries 1.18/2 0.1s
pl-algonquin-100-disc  passes-s1  total  35.5 km (flight  28.8, transit  12.8, legs  6, U 3) t90  8.3 min off 1.12/3 K 11 cv 0.12 viol 4 hull 0.67 entries 1.18/2 0.1s
pl-algonquin-100-disc  passes-s2  total  35.5 km (flight  28.8, transit  12.8, legs  6, U 3) t90  8.3 min off 1.12/3 K 11 cv 0.12 viol 4 hull 0.67 entries 1.18/2 0.1s
pl-algonquin-200-disc  old        total  46.7 km (flight  35.0, transit   8.0, legs  7, U 5) t90 11.3 min off 0.98/3 K 13 cv 0.11 viol 0 hull 0.66 entries 1.00/1 0.3s
pl-algonquin-200-disc  passes-s0  total  41.5 km (flight  36.9, transit  15.2, legs  9, U 3) t90 10.2 min off 1.13/3 K 12 cv 0.16 viol 0 hull 0.66 entries 1.17/3 0.2s
pl-algonquin-200-disc  passes-s1  total  38.6 km (flight  34.0, transit  10.4, legs  5, U 1) t90 10.4 min off 1.04/3 K 13 cv 0.14 viol 0 hull 0.66 entries 1.00/1 0.3s
pl-algonquin-200-disc  passes-s2  total  34.9 km (flight  30.2, transit   7.6, legs  4, U 2) t90  9.1 min off 1.08/3 K 13 cv 0.16 viol 0 hull 0.66 entries 1.00/1 0.3s
pl-algonquin-400-disc  old        total  58.9 km (flight  46.3, transit  12.1, legs  8, U 5) t90 15.6 min off 1.07/3 K 12 cv 0.17 viol 1 hull 0.54 entries 1.17/2 1.1s
pl-algonquin-400-disc  passes-s0  total  43.5 km (flight  38.5, transit  12.4, legs 10, U 1) t90 11.9 min off 1.26/3 K 13 cv 0.25 viol 0 hull 0.66 entries 1.00/1 0.8s
pl-algonquin-400-disc  passes-s1  total  43.5 km (flight  38.5, transit  12.4, legs 10, U 1) t90 11.9 min off 1.26/3 K 13 cv 0.25 viol 0 hull 0.66 entries 1.00/1 1.0s
pl-algonquin-400-disc  passes-s2  total  43.5 km (flight  38.5, transit  12.4, legs 10, U 1) t90 11.9 min off 1.26/3 K 13 cv 0.25 viol 0 hull 0.66 entries 1.00/1 1.0s
pl-algonquin-816-disc  old        total  69.2 km (flight  57.0, transit  17.3, legs 13, U 8) t90 18.7 min off 1.24/4 K 12 cv 0.18 viol 1 hull 0.56 entries 1.00/1 3.8s
pl-algonquin-816-disc  passes-s0  total  58.3 km (flight  52.7, transit  17.3, legs 14, U 4) t90 15.6 min off 1.35/4 K 13 cv 0.25 viol 2 hull 0.63 entries 1.00/1 3.8s
pl-algonquin-816-disc  passes-s1  total  48.0 km (flight  42.2, transit  11.1, legs  9, U 2) t90 13.1 min off 1.44/4 K 14 cv 0.17 viol 2 hull 0.56 entries 1.00/1 3.2s
pl-algonquin-816-disc  passes-s2  total  48.0 km (flight  42.2, transit  11.1, legs  9, U 2) t90 13.1 min off 1.44/4 K 14 cv 0.17 viol 2 hull 0.56 entries 1.00/1 3.2s
pl-bausau-100-disc     old        total  31.2 km (flight  22.1, transit   7.9, legs  3, U 1) t90  8.1 min off 1.17/3 K 11 cv 0.09 viol 1 hull 0.66 entries 1.00/1 0.1s
pl-bausau-100-disc     passes-s0  total  27.9 km (flight  22.9, transit   7.9, legs  4, U 1) t90  7.5 min off 1.14/3 K 11 cv 0.14 viol 2 hull 0.69 entries 1.27/3 0.1s
pl-bausau-100-disc     passes-s1  total  23.4 km (flight  17.6, transit   4.0, legs  2, U 0) t90  6.6 min off 1.09/3 K 11 cv 0.14 viol 2 hull 0.67 entries 1.18/2 0.1s
pl-bausau-100-disc     passes-s2  total  17.5 km (flight  12.9, transit   0.0, legs  0, U 0) t90  4.7 min off 1.13/3 K 11 cv 0.16 viol 0 hull 0.67 entries 1.00/1 0.1s
pl-bausau-200-disc     old        total  45.8 km (flight  37.7, transit  13.5, legs  8, U 4) t90 11.2 min off 0.98/3 K 13 cv 0.24 viol 1 hull 0.63 entries 1.00/1 0.3s
pl-bausau-200-disc     passes-s0  total  35.9 km (flight  29.4, transit   7.6, legs  6, U 4) t90  9.5 min off 1.18/3 K 12 cv 0.13 viol 0 hull 0.65 entries 1.00/1 0.2s
pl-bausau-200-disc     passes-s1  total  30.6 km (flight  24.9, transit   4.5, legs  4, U 3) t90  8.2 min off 1.23/3 K 12 cv 0.13 viol 0 hull 0.65 entries 1.00/1 0.2s
pl-bausau-200-disc     passes-s2  total  30.6 km (flight  24.9, transit   4.5, legs  4, U 3) t90  8.2 min off 1.23/3 K 12 cv 0.13 viol 0 hull 0.65 entries 1.00/1 0.2s
pl-bausau-400-disc     old        total  59.0 km (flight  48.3, transit  18.2, legs 11, U 5) t90 14.9 min off 1.15/3 K 14 cv 0.22 viol 0 hull 0.65 entries 1.00/1 0.9s
pl-bausau-400-disc     passes-s0  total  53.6 km (flight  48.8, transit  12.4, legs 12, U 7) t90 14.5 min off 1.07/3 K 12 cv 0.08 viol 0 hull 0.68 entries 1.00/1 1.1s
pl-bausau-400-disc     passes-s1  total  37.6 km (flight  32.9, transit   4.8, legs  7, U 2) t90 10.8 min off 1.07/3 K 11 cv 0.10 viol 1 hull 0.59 entries 1.00/1 0.9s
pl-bausau-400-disc     passes-s2  total  33.5 km (flight  29.3, transit   2.7, legs  3, U 0) t90 10.1 min off 1.06/3 K 13 cv 0.16 viol 0 hull 0.73 entries 1.00/1 0.8s
pl-bausau-816-disc     old        total  64.0 km (flight  54.6, transit  21.5, legs 10, U 4) t90 16.0 min off 1.38/4 K 12 cv 0.27 viol 1 hull 0.61 entries 1.00/1 2.8s
pl-bausau-816-disc     passes-s0  total  52.3 km (flight  47.2, transit  12.9, legs 14, U 3) t90 15.5 min off 1.32/4 K 13 cv 0.15 viol 0 hull 0.65 entries 1.00/1 2.8s
pl-bausau-816-disc     passes-s1  total  41.7 km (flight  36.8, transit   6.9, legs  9, U 2) t90 12.3 min off 1.41/4 K 13 cv 0.19 viol 0 hull 0.66 entries 1.00/1 2.4s
pl-bausau-816-disc     passes-s2  total  36.3 km (flight  32.0, transit   4.4, legs  6, U 1) t90 10.8 min off 1.38/4 K 13 cv 0.15 viol 0 hull 0.69 entries 1.00/1 2.0s
```
