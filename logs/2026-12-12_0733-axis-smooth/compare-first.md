# Bản thử đầu: cũ, men biên, đường trên biên làm mịn (dung sai 1 và 0), 12 bản đồ

- Bắt đầu: 2026-12-12 07:34:16, chạy 71 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-12_0733-axis-smooth/compare_smooth.py logs/2026-12-12_0733-axis-smooth/compare-first.json old= passes=--route,passes smooth-t1=--route,smooth,--tolerance,1 smooth-t0=--route,smooth,--tolerance,0
```

**Kết quả**

```text
pl-kego-100-disc       old        total  21.8 km (flight  11.8, transit   0.0, U 0) sharp  19 turn   42.7 deg/km t90  5.1 off 1.26/3 beyond  0 K 12 cv 0.14 viol 1 hull 0.67 entries 1 0.3s
pl-kego-100-disc       passes     total  20.2 km (flight  10.3, transit   0.0, U 0) sharp  19 turn   42.9 deg/km t90  4.8 off 1.34/3 beyond  0 K 12 cv 0.14 viol 3 hull 0.67 entries 1 0.1s
pl-kego-100-disc       smooth-t1  total  18.3 km (flight   8.8, transit   0.0, U 1) sharp   4 turn   66.2 deg/km t90  4.6 off 1.55/4 beyond  3 K 11 cv 0.15 viol 6 hull 0.63 entries 1 0.1s
pl-kego-100-disc       smooth-t0  total  24.5 km (flight  14.3, transit   2.2, U 1) sharp  18 turn   64.7 deg/km t90  5.8 off 1.21/3 beyond  0 K 12 cv 0.14 viol 2 hull 0.60 entries 1 0.1s
pl-kego-200-disc       old        total  45.0 km (flight  36.0, transit  10.4, U 4) sharp 100 turn  104.0 deg/km t90 11.8 off 1.01/3 beyond  0 K 12 cv 0.09 viol 0 hull 0.66 entries 1 0.4s
pl-kego-200-disc       passes     total  32.9 km (flight  28.9, transit   7.6, U 1) sharp  91 turn   98.2 deg/km t90  8.9 off 1.11/3 beyond  0 K 13 cv 0.11 viol 0 hull 0.66 entries 1 0.3s
pl-kego-200-disc       smooth-t1  total  27.7 km (flight  16.7, transit   2.8, U 2) sharp  13 turn   78.4 deg/km t90  6.6 off 1.53/4 beyond 14 K 13 cv 0.14 viol 7 hull 0.72 entries 2 0.3s
pl-kego-200-disc       smooth-t0  total  45.8 km (flight  34.8, transit  10.3, U 8) sharp  30 turn  115.1 deg/km t90 11.3 off 1.02/3 beyond  0 K 13 cv 0.12 viol 0 hull 0.71 entries 1 0.5s
pl-kego-400-disc       old        total  65.7 km (flight  56.2, transit  17.9, U 8) sharp 117 turn  114.6 deg/km t90 17.5 off 0.97/3 beyond  0 K 12 cv 0.14 viol 2 hull 0.53 entries 1 1.9s
pl-kego-400-disc       passes     total  38.8 km (flight  35.5, transit   7.0, U 1) sharp  78 turn  101.1 deg/km t90 11.2 off 1.08/3 beyond  0 K 12 cv 0.17 viol 0 hull 0.71 entries 1 1.2s
pl-kego-400-disc       smooth-t1  total  33.7 km (flight  30.4, transit   4.6, U 3) sharp  15 turn   88.4 deg/km t90  9.5 off 1.11/3 beyond  0 K 13 cv 0.16 viol 0 hull 0.72 entries 1 1.5s
pl-kego-400-disc       smooth-t0  total  33.7 km (flight  30.4, transit   4.6, U 3) sharp  15 turn   88.4 deg/km t90  9.5 off 1.11/3 beyond  0 K 13 cv 0.16 viol 0 hull 0.72 entries 1 1.4s
pl-kego-816-disc       old        total  60.9 km (flight  51.5, transit  15.8, U 5) sharp 120 turn  114.2 deg/km t90 16.5 off 1.28/4 beyond  0 K 13 cv 0.12 viol 0 hull 0.68 entries 1 4.0s
pl-kego-816-disc       passes     total  42.6 km (flight  38.0, transit   9.1, U 3) sharp  85 turn  103.5 deg/km t90 11.1 off 1.46/4 beyond  0 K 13 cv 0.20 viol 0 hull 0.66 entries 1 2.9s
pl-kego-816-disc       smooth-t1  total  36.9 km (flight  33.6, transit   6.0, U 4) sharp  15 turn   95.2 deg/km t90 10.5 off 1.46/5 beyond  2 K 12 cv 0.17 viol 2 hull 0.72 entries 1 3.5s
pl-kego-816-disc       smooth-t0  total  41.8 km (flight  37.6, transit   7.5, U 6) sharp  20 turn  112.1 deg/km t90 11.7 off 1.39/4 beyond  0 K 13 cv 0.17 viol 0 hull 0.68 entries 1 3.7s
pl-algonquin-100-disc  old        total  41.6 km (flight  31.6, transit   9.9, U 2) sharp  70 turn   86.0 deg/km t90 10.4 off 0.77/3 beyond  0 K 13 cv 0.17 viol 1 hull 0.65 entries 1 0.3s
pl-algonquin-100-disc  passes     total  35.5 km (flight  28.8, transit  12.8, U 3) sharp  55 turn   78.5 deg/km t90  8.3 off 1.12/3 beyond  0 K 11 cv 0.12 viol 4 hull 0.67 entries 2 0.1s
pl-algonquin-100-disc  smooth-t1  total  21.8 km (flight  14.6, transit   1.9, U 2) sharp  15 turn   89.8 deg/km t90  5.3 off 1.26/4 beyond  1 K 12 cv 0.20 viol 3 hull 0.67 entries 2 0.2s
pl-algonquin-100-disc  smooth-t0  total  24.1 km (flight  16.9, transit   2.8, U 3) sharp  20 turn   97.9 deg/km t90  6.0 off 1.16/3 beyond  0 K 12 cv 0.20 viol 2 hull 0.67 entries 2 0.2s
pl-algonquin-200-disc  old        total  46.7 km (flight  35.0, transit   8.0, U 5) sharp  68 turn   94.6 deg/km t90 11.3 off 0.98/3 beyond  0 K 13 cv 0.11 viol 0 hull 0.66 entries 1 0.5s
pl-algonquin-200-disc  passes     total  34.9 km (flight  30.2, transit   7.6, U 2) sharp  79 turn   95.5 deg/km t90  9.1 off 1.08/3 beyond  0 K 13 cv 0.16 viol 0 hull 0.66 entries 1 0.4s
pl-algonquin-200-disc  smooth-t1  total  28.5 km (flight  20.9, transit   4.0, U 1) sharp   7 turn   66.6 deg/km t90  7.3 off 1.25/4 beyond  7 K 13 cv 0.12 viol 4 hull 0.66 entries 1 0.5s
pl-algonquin-200-disc  smooth-t0  total  30.6 km (flight  25.3, transit   6.5, U 2) sharp  14 turn   74.8 deg/km t90  8.1 off 1.09/3 beyond  0 K 13 cv 0.19 viol 0 hull 0.71 entries 1 0.4s
pl-algonquin-400-disc  old        total  58.9 km (flight  46.3, transit  12.1, U 5) sharp  95 turn   94.9 deg/km t90 15.6 off 1.07/3 beyond  0 K 12 cv 0.17 viol 1 hull 0.54 entries 2 2.1s
pl-algonquin-400-disc  passes     total  43.5 km (flight  38.5, transit  12.4, U 1) sharp  78 turn  104.7 deg/km t90 11.9 off 1.26/3 beyond  0 K 13 cv 0.25 viol 0 hull 0.66 entries 1 1.4s
pl-algonquin-400-disc  smooth-t1  total  33.2 km (flight  26.7, transit   3.7, U 2) sharp  16 turn   94.4 deg/km t90  9.0 off 1.30/4 beyond 12 K 13 cv 0.18 viol 6 hull 0.66 entries 1 1.5s
pl-algonquin-400-disc  smooth-t0  total  43.0 km (flight  37.9, transit   8.8, U 5) sharp  26 turn  108.3 deg/km t90 12.4 off 1.07/3 beyond  0 K 11 cv 0.11 viol 0 hull 0.66 entries 2 1.7s
pl-algonquin-816-disc  old        total  69.2 km (flight  57.0, transit  17.3, U 8) sharp 127 turn  118.3 deg/km t90 18.7 off 1.24/4 beyond  0 K 12 cv 0.18 viol 1 hull 0.56 entries 1 4.9s
pl-algonquin-816-disc  passes     total  45.3 km (flight  40.4, transit   9.3, U 3) sharp  91 turn  101.9 deg/km t90 12.2 off 1.46/4 beyond  0 K 13 cv 0.15 viol 1 hull 0.63 entries 1 3.3s
pl-algonquin-816-disc  smooth-t1  total  36.7 km (flight  30.1, transit   4.2, U 2) sharp  11 turn   87.2 deg/km t90 10.5 off 1.59/5 beyond  4 K 13 cv 0.12 viol 4 hull 0.65 entries 2 3.4s
pl-algonquin-816-disc  smooth-t0  total  43.1 km (flight  36.5, transit   6.8, U 4) sharp  18 turn  104.1 deg/km t90 12.5 off 1.46/4 beyond  0 K 13 cv 0.14 viol 0 hull 0.65 entries 2 3.7s
pl-bausau-100-disc     old        total  31.2 km (flight  22.1, transit   7.9, U 1) sharp  35 turn   61.8 deg/km t90  8.1 off 1.17/3 beyond  0 K 11 cv 0.09 viol 1 hull 0.66 entries 1 0.2s
pl-bausau-100-disc     passes     total  17.5 km (flight  12.9, transit   0.0, U 0) sharp  26 turn   56.0 deg/km t90  4.7 off 1.13/3 beyond  0 K 11 cv 0.16 viol 0 hull 0.67 entries 1 0.1s
pl-bausau-100-disc     smooth-t1  total  16.3 km (flight  11.6, transit   0.5, U 0) sharp   8 turn   65.4 deg/km t90  4.6 off 1.09/4 beyond  1 K 11 cv 0.10 viol 2 hull 0.67 entries 2 0.2s
pl-bausau-100-disc     smooth-t0  total  18.5 km (flight  12.9, transit   0.2, U 0) sharp   5 turn   49.3 deg/km t90  4.8 off 0.98/3 beyond  0 K 11 cv 0.08 viol 0 hull 0.71 entries 1 0.2s
pl-bausau-200-disc     old        total  45.8 km (flight  37.7, transit  13.5, U 4) sharp  78 turn   94.9 deg/km t90 11.2 off 0.98/3 beyond  0 K 13 cv 0.24 viol 1 hull 0.63 entries 1 0.5s
pl-bausau-200-disc     passes     total  30.6 km (flight  24.9, transit   4.5, U 3) sharp  69 turn  109.3 deg/km t90  8.2 off 1.23/3 beyond  0 K 12 cv 0.13 viol 0 hull 0.65 entries 1 0.3s
pl-bausau-200-disc     smooth-t1  total  18.2 km (flight  12.8, transit   0.4, U 0) sharp   4 turn   52.0 deg/km t90  4.8 off 1.38/4 beyond  5 K 12 cv 0.14 viol 4 hull 0.68 entries 1 0.4s
pl-bausau-200-disc     smooth-t0  total  25.6 km (flight  20.4, transit   3.2, U 3) sharp  12 turn   84.3 deg/km t90  7.0 off 1.13/3 beyond  0 K 11 cv 0.06 viol 0 hull 0.65 entries 1 0.4s
pl-bausau-400-disc     old        total  59.0 km (flight  48.3, transit  18.2, U 5) sharp  77 turn   92.8 deg/km t90 14.9 off 1.15/3 beyond  0 K 14 cv 0.22 viol 0 hull 0.65 entries 1 1.3s
pl-bausau-400-disc     passes     total  33.5 km (flight  29.3, transit   2.7, U 0) sharp  79 turn   96.6 deg/km t90 10.1 off 1.06/3 beyond  0 K 13 cv 0.16 viol 0 hull 0.73 entries 1 1.0s
pl-bausau-400-disc     smooth-t1  total  31.6 km (flight  26.4, transit   0.2, U 0) sharp   5 turn   65.0 deg/km t90  9.7 off 1.04/4 beyond  4 K 12 cv 0.08 viol 3 hull 0.66 entries 1 1.6s
pl-bausau-400-disc     smooth-t0  total  35.7 km (flight  30.4, transit   1.8, U 2) sharp  14 turn   81.5 deg/km t90 10.8 off 0.94/3 beyond  0 K 12 cv 0.07 viol 0 hull 0.67 entries 1 1.8s
pl-bausau-816-disc     old        total  64.0 km (flight  54.6, transit  21.5, U 4) sharp  91 turn   89.9 deg/km t90 16.0 off 1.38/4 beyond  0 K 12 cv 0.27 viol 1 hull 0.61 entries 1 3.8s
pl-bausau-816-disc     passes     total  36.3 km (flight  32.0, transit   4.4, U 1) sharp  89 turn  107.1 deg/km t90 10.8 off 1.38/4 beyond  0 K 13 cv 0.15 viol 0 hull 0.69 entries 1 2.8s
pl-bausau-816-disc     smooth-t1  total  33.3 km (flight  28.8, transit   2.0, U 1) sharp  19 turn   86.8 deg/km t90 10.1 off 1.36/5 beyond  5 K 13 cv 0.18 viol 3 hull 0.70 entries 1 4.7s
pl-bausau-816-disc     smooth-t0  total  36.1 km (flight  31.9, transit   3.1, U 2) sharp  24 turn   92.9 deg/km t90 10.9 off 1.29/4 beyond  0 K 13 cv 0.14 viol 0 hull 0.65 entries 1 4.4s
```
